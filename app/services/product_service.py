from typing import Optional, List, Set
import json
import uuid
from sqlalchemy.orm import Session
from app.models.product import Product
from app.models.inventory import Inventory
from app.repositories.product_repository import ProductRepository
from app.services.base import BaseService
from app.core.governance import (
    ACTION_CREATE, ACTION_EDIT, PRODUCT_GOVERNANCE_KEYS, PRODUCT_INFORMATIONAL_KEYS,
    PRODUCT_LINE_VALUES, can_create_product, can_edit_informational,
)
from app.core.exceptions import ValidationError, NotFoundError, ConflictError
from app.services.mutation_log_service import MutationLogService
from app.services.evidence_service import EvidenceService
from app.services.product_knowledge_service import ProductKnowledgeService
from app.services.duplicate_check_service import DuplicateCheckService, _norm
from app.models.duplicate_check_audit import DuplicateCheckAudit
from app.models.user_role import ROLE_ADMIN, ROLE_EDITOR, ROLE_PO, ROLE_REVIEWER_QA


class ProductService(BaseService[Product, ProductRepository]):
    def __init__(self, db: Session):
        super().__init__(ProductRepository(db), db)
        self.log = MutationLogService(db)

    def find_by_brand(self, brand: str) -> List[Product]:
        return self.repository.find_by_brand(brand)

    def find_by_identity_status(self, status: str) -> List[Product]:
        return self.repository.find_by_identity_status(status)

    def find_by_qa_verdict(self, verdict: str) -> List[Product]:
        return self.repository.find_by_qa_verdict(verdict)

    def get_with_inventory(self, product_id: str) -> Optional[Product]:
        return self.repository.get_with_inventory(product_id)

    def get_verified_products(self) -> List[Product]:
        """Return verified catalog products except those explicitly archived."""
        return self.repository.find_verified_catalog_products()

    def get_products_with_valid_qa(self) -> List[Product]:
        return self.repository.find_by_qa_verdict("VALID")

    def list_all(self) -> List[Product]:
        """Return all products for authorized operational catalog views."""
        return self.repository.list_all()

    def identify_by_gtin(self, barcode_gtin: str) -> dict:
        """WP-1: read-only exact GTIN identification against Product Master.

        Does not create Product, write DuplicateCheckAudit, change lifecycle/QA,
        or mutate inventory. Returns MATCH | NO_MATCH | INVALID only.
        """
        if barcode_gtin is None:
            return {"result": "INVALID", "reason": "EMPTY_GTIN", "product": None}
        value = str(barcode_gtin).strip()
        if not value:
            return {"result": "INVALID", "reason": "EMPTY_GTIN", "product": None}
        # Basic character check: GTIN digits only (8–14). Reject other tokens without DB write.
        if not value.isdigit() or not (8 <= len(value) <= 14):
            return {"result": "INVALID", "reason": "MALFORMED_GTIN", "product": None}

        product = self.repository.find_by_barcode_gtin(value)
        if product is None:
            return {
                "result": "NO_MATCH",
                "reason": "GTIN_NOT_IN_PRODUCT_MASTER",
                "product": None,
                "intake_hint": "Route operator to official Product Intake; do not auto-create.",
            }
        return {
            "result": "MATCH",
            "reason": "EXACT_BARCODE",
            "product": {
                "product_id": product.product_id,
                "brand": product.brand,
                "product_name": product.product_name,
                "variant": product.variant,
                "size_value": product.size_value,
                "size_unit": product.size_unit,
                "barcode_gtin": product.barcode_gtin,
                "product_line": product.product_line,
                "status": product.status,
                "identity_status": product.identity_status,
                "qa_verdict": product.qa_verdict,
            },
        }

    def update(self, id: str, **kwargs) -> Optional[Product]:
        blocked = set(kwargs.keys()) & PRODUCT_GOVERNANCE_KEYS
        if blocked:
            raise ValidationError(
                f"Governance fields cannot be updated via generic service update: {sorted(blocked)}"
            )
        return self.repository.update(id, **kwargs)

    def create_product_with_inventory(
        self, product_data: dict, actor_id: str = "system", roles: Optional[Set[str]] = None,
    ) -> Product:
        roles = roles or set()
        if roles and not can_create_product(roles):
            raise ValidationError("Unauthorized to CREATE Product")
        data = dict(product_data)
        knowledge_use_cases = data.pop("knowledge_use_cases", None)
        knowledge_evidence_claim = data.pop("knowledge_evidence_claim", None)
        knowledge_evidence_source_reference = data.pop("knowledge_evidence_source_reference", None)
        # Intake-only resolution token (not a Product column). Allows create after
        # POSSIBLE_MATCH when operator recorded decision=NEW on that check_id.
        duplicate_check_id = data.pop("duplicate_check_id", None)
        product_id = data.get("product_id")
        if product_id and self.get_by_id(product_id):
            raise ConflictError(f"Product {product_id} already exists")

        # WP-01: enforce existing DuplicateCheck on real create path (no new algorithm).
        self._enforce_duplicate_check_on_create(
            data, actor_id=actor_id, roles=roles, duplicate_check_id=duplicate_check_id
        )
        # Generate the persistent identifier only after DuplicateCheck and any
        # required operator decision have passed. Never bind a POSSIBLE_MATCH
        # decision to an identifier that the system invents afterward.
        if not product_id:
            for _ in range(5):
                candidate_id = f"HBI-PROD-{uuid.uuid4().hex[:16].upper()}"
                if not self.get_by_id(candidate_id):
                    data["product_id"] = candidate_id
                    break
            else:
                raise ConflictError("Could not allocate a unique system product_id; retry create")
        # Product Line V1: required on create; operator value only (no inference).
        self._enforce_product_line_on_write(data, required=True)
        for k in list(PRODUCT_GOVERNANCE_KEYS):
            data.pop(k, None)
        data["status"] = "DRAFT"
        data["qa_verdict"] = "PENDING"
        data["identity_status"] = "NEEDS_REVIEW"
        product = self.create(**data)
        inventory = self.db.query(Inventory).filter(
            Inventory.product_id == product.product_id
        ).first()
        if not inventory:
            inventory = Inventory(
                inventory_id=f"INV-{product.product_id}-{uuid.uuid4().hex[:8]}",
                product_id=product.product_id,
                # Inventory row is only the stock ledger anchor. Product registration
                # must not imply physical stock; only Stock-In creates sellable units.
                quantity_available=0, quantity_reserved=0,
                stock_status="OUT_OF_STOCK",
            )
            self.db.add(inventory)
            self.db.flush()
        role = next((r for r in (ROLE_PO, ROLE_REVIEWER_QA, ROLE_EDITOR, ROLE_ADMIN) if r in roles), None)
        self.log.append(
            actor_id=actor_id, actor_role=role, action=ACTION_CREATE,
            target_id=product.product_id, before=None,
            after=self.log.product_snapshot(product), resulting_state=product.status,
        )

        # Product Intake now creates the governed knowledge/evidence seed used
        # by Recommendation. The seed remains UNKNOWN/PENDING until QA verifies it.
        if knowledge_use_cases:
            EvidenceService(self.db).add_evidence({
                "product_id": product.product_id,
                "source_type": "OPERATOR_DECLARATION",
                "source_reference": knowledge_evidence_source_reference or "PRODUCT_INTAKE",
                "claim": knowledge_evidence_claim or knowledge_use_cases,
                "claim_type": "UNKNOWN",
                "field": "known_use_cases",
                "market_region": product.market_region,
                "evidence_strength": "UNVERIFIED",
                "evidence_status": "UNKNOWN",
                "qa_status": "PENDING",
            })
            knowledge = ProductKnowledgeService(self.db)
            knowledge.update_from_evidence(product.product_id)

        return product

    def _enforce_product_line_on_write(self, data: dict, *, required: bool) -> None:
        """Validate product_line allowlist. required=True for create; False for PATCH."""
        if "product_line" not in data:
            if required:
                raise ValidationError("product_line is required")
            return
        raw = data.get("product_line")
        if raw is None or (isinstance(raw, str) and not str(raw).strip()):
            if required:
                raise ValidationError("product_line is required")
            raise ValidationError("product_line cannot be empty")
        line = str(raw).strip().upper()
        if line not in PRODUCT_LINE_VALUES:
            raise ValidationError(
                f"Invalid product_line: {raw!r}; allowed: {sorted(PRODUCT_LINE_VALUES)}"
            )
        data["product_line"] = line

    def _enforce_duplicate_check_on_create(
        self,
        data: dict,
        *,
        actor_id: str,
        roles: Set[str],
        duplicate_check_id: Optional[str],
    ) -> None:
        """Enforce DuplicateCheck on intake create without changing match rules.

        - NEW → allow create
        - EXISTING → ConflictError (exact product_id or barcode)
        - POSSIBLE_MATCH → require prior operator decision=NEW on duplicate_check_id
          bound to the same identity as create payload (input_snapshot match)
        """
        dup = DuplicateCheckService(self.db).check(dict(data), actor_id=actor_id, roles=roles)
        result = dup.get("result")
        check_id = dup.get("check_id")
        reason = dup.get("reason")
        if result == "NEW":
            return
        if result == "EXISTING":
            raise ConflictError(
                f"DuplicateCheck EXISTING ({reason}); check_id={check_id}. "
                "Create is blocked for exact product_id or barcode match."
            )
        if result == "POSSIBLE_MATCH":
            if not duplicate_check_id:
                raise ValidationError(
                    f"DuplicateCheck POSSIBLE_MATCH requires operator review "
                    f"(check_id={check_id}; operator_decision_required=true). "
                    "Record decision=NEW via duplicate-check audit, then retry create "
                    "with duplicate_check_id."
                )
            audit = (
                self.db.query(DuplicateCheckAudit)
                .filter(DuplicateCheckAudit.check_id == duplicate_check_id)
                .first()
            )
            if audit is None:
                raise ValidationError(
                    f"duplicate_check_id={duplicate_check_id} not found for POSSIBLE_MATCH resolution"
                )
            decision = json.loads(audit.operator_decision) if audit.operator_decision else None
            if not decision or str(decision.get("decision", "")).upper() != "NEW":
                raise ValidationError(
                    f"POSSIBLE_MATCH check_id={duplicate_check_id} has no operator decision=NEW"
                )
            # Bind decision to the same product identity as this create payload.
            snapshot = json.loads(audit.input_snapshot) if audit.input_snapshot else None
            if not isinstance(snapshot, dict):
                raise ValidationError(
                    f"duplicate_check_id={duplicate_check_id} has invalid input_snapshot"
                )
            if not self._duplicate_snapshot_matches_create(snapshot, data):
                raise ValidationError(
                    f"duplicate_check_id={duplicate_check_id} input_snapshot does not match "
                    "current create payload; operator NEW decision is not transferable"
                )
            return
        raise ValidationError(f"Unexpected DuplicateCheck result={result} check_id={check_id}")

    @staticmethod
    def _duplicate_snapshot_matches_create(snapshot: dict, data: dict) -> bool:
        """True when audit input_snapshot identity fields match create payload."""
        keys = (
            "product_id",
            "barcode_gtin",
            "brand",
            "product_name",
            "variant",
            "size_unit",
            "packaging_version",
        )
        for key in keys:
            if _norm(snapshot.get(key)) != _norm(data.get(key)):
                return False
        # size_value: compare numerically when both present
        sv_a, sv_b = snapshot.get("size_value"), data.get("size_value")
        if sv_a is None and sv_b is None:
            return True
        if sv_a is None or sv_b is None:
            return False
        try:
            return float(sv_a) == float(sv_b)
        except (TypeError, ValueError):
            return _norm(sv_a) == _norm(sv_b)

    def edit_informational(self, product_id: str, updates: dict, actor_id: str, roles: Set[str]) -> Product:
        if not can_edit_informational(roles):
            raise ValidationError("Unauthorized to EDIT informational Product fields")
        blocked = set(updates.keys()) & PRODUCT_GOVERNANCE_KEYS
        if blocked:
            raise ValidationError(f"Governance fields forbidden on informational edit: {sorted(blocked)}")
        clean = {k: v for k, v in updates.items() if k in PRODUCT_INFORMATIONAL_KEYS}
        if "product_line" in clean:
            self._enforce_product_line_on_write(clean, required=False)
        product = self.get_by_id(product_id)
        if not product:
            raise NotFoundError(f"Product {product_id} not found")
        before = self.log.product_snapshot(product)
        updated = self.repository.update(product_id, **clean)
        if not updated:
            raise NotFoundError(f"Product {product_id} not found")
        after = self.log.product_snapshot(updated)
        role = next((r for r in (ROLE_PO, ROLE_REVIEWER_QA, ROLE_EDITOR, ROLE_ADMIN) if r in roles), None)
        field_diff = {k: {"old": before.get(k), "new": after.get(k)}
                      for k in clean if before.get(k) != after.get(k)}
        self.log.append(
            actor_id=actor_id, actor_role=role, action=ACTION_EDIT, target_id=product_id,
            before=before, after=after, diff=field_diff, resulting_state=updated.status,
        )
        return updated

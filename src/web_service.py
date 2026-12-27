import os
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import UploadFile

from src.data_loader import load_transactions
from src.generators import filter_by_currency
from src.processing import filter_by_state, process_bank_search, sort_by_date
from src.widget import get_date, mask_account_card


def _format_card(tx: Dict[str, Any]) -> Dict[str, Any]:
    op = tx.get("operationAmount")
    if isinstance(op, dict):
        amount = op.get("amount", "")
        currency = op.get("currency", {}).get("code", "")
    else:
        amount = tx.get("amount", "")
        currency = tx.get("currency_code", "")
    return {
        "formatted_date": get_date(str(tx.get("date") or "")) if tx.get("date") else "",
        "description": tx.get("description", "Без описания"),
        "masked_from": mask_account_card(str(tx["from"])) if tx.get("from") else "Не указан",
        "masked_to": mask_account_card(str(tx["to"])) if tx.get("to") else "Не указан",
        "amount_display": amount,
        "currency_display": currency,
        "state": str(tx.get("state") or "UNKNOWN").upper(),
    }


async def load_and_filter(
    preset_file: str,
    upload_file: Optional[UploadFile],
    status: str,
    sort_order: str,
    only_rub: bool,
    keyword: str,
) -> tuple[List[Dict[str, Any]], str]:
    if upload_file and upload_file.filename:
        with tempfile.NamedTemporaryFile(delete=False, suffix=Path(upload_file.filename).suffix.lower()) as tmp:
            tmp.write(await upload_file.read())
            tmp_path = tmp.name
        try:
            raw = load_transactions(tmp_path)
        finally:
            os.remove(tmp_path)
        source_name = upload_file.filename
    else:
        raw, source_name = load_transactions(preset_file), Path(preset_file).name

    result = [tx for tx in raw if tx.get("state")]
    if status != "ALL":
        result = filter_by_state(result, status)
    if sort_order in ("desc", "asc"):
        result = sort_by_date(result, reverse=(sort_order == "desc"))
    if only_rub:
        result = list(filter_by_currency(result, "RUB"))
    if keyword.strip():
        result = process_bank_search(result, keyword.strip())

    return [_format_card(tx) for tx in result], source_name

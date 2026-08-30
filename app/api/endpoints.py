from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, HttpUrl
from app.services.scraper import fetch_menu_content
from app.services.gemini_extractor import extract_menu_with_gemini
from app.services.processor import MenuProcessor, validate_menu_completeness
from app.services.exporter import generate_outputs
from app.core.config import settings
import logging
import os

logger = logging.getLogger(__name__)

router = APIRouter()

class ProcessMenuRequest(BaseModel):
    url: str

class ProcessMenuResponse(BaseModel):
    success: bool
    job_id: str
    output_dir: str
    files: list[str]
    token_usage: dict
    extraction_method: str
    message: str

@router.post("/process-menu", response_model=ProcessMenuResponse)
async def process_menu(request: ProcessMenuRequest):
    try:
        logger.info(f"Starting extraction for URL: {request.url}")
        
        from app.services.scraper import fetch_with_playwright
        import json
        
        # 1. Initial Fetch
        content, method, debug_info = await fetch_menu_content(request.url)
        
        # 2. Extract with Gemini (with max attempts and fallback)
        attempts = 0
        menu = None
        total_tokens = {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}
        
        while attempts < settings.MAX_EXTRACTION_ATTEMPTS:
            attempts += 1
            menu, tokens = extract_menu_with_gemini(content, request.url, method)
            
            # Aggregate tokens
            for k in total_tokens:
                total_tokens[k] += tokens.get(k, 0)
                
            if validate_menu_completeness(menu, content):
                break
                
            logger.warning(f"Attempt {attempts} returned incomplete menu.")
            
            # If we used HTTP and failed, try Playwright for the next attempt
            if not validate_menu_completeness(menu, content) and method == "http" and attempts < settings.MAX_EXTRACTION_ATTEMPTS:
                logger.info("Falling back to Playwright due to incomplete extraction.")
                content, method, debug_info = await fetch_with_playwright(request.url, debug_info)
            
        is_complete = menu is not None and validate_menu_completeness(menu, content)
        if not is_complete:
            logger.error("Failed to extract a materially complete menu.")
            
        # Add metadata to the menu object
        if menu and menu.metadata:
            menu.metadata.source_url = request.url
            menu.metadata.extraction_method = method
            menu.metadata.gemini_model = settings.GEMINI_MODEL
            menu.metadata.gemini_call_count = attempts
            menu.metadata.input_tokens = total_tokens["input_tokens"]
            menu.metadata.output_tokens = total_tokens["output_tokens"]
            menu.metadata.total_tokens = total_tokens["total_tokens"]
        
        # 3. Process and normalize data
        processor = MenuProcessor()
        cat_items, item_vars, item_attrs, attr_opts = [], [], [], []
        if menu:
            cat_items, item_vars, item_attrs, attr_opts = processor.process(menu)
        
        # 4. Generate Outputs
        output_dir, file_paths = generate_outputs(cat_items, item_vars, item_attrs, attr_opts)
        
        # Build Debug Report
        counts = {"categories": 0, "items": 0, "variants": 0, "addons": 0, "options": 0}
        if menu:
            counts["categories"] = len(menu.categories)
            counts["items"] = sum(len(c.items) for c in menu.categories)
            counts["variants"] = sum(len(i.variants) for c in menu.categories for i in c.items)
            counts["addons"] = sum(len(i.addons) for c in menu.categories for i in c.items)
            counts["options"] = sum(len(a.options) for c in menu.categories for i in c.items for a in i.addons)

        debug_report = {
            "1_extraction_method": method,
            "2_chars_before_cleaning": debug_info.get(f"{method}_raw_chars", 0),
            "3_chars_after_cleaning": debug_info.get(f"{method}_cleaned_chars", 0),
            "4_json_ld_found": debug_info.get("has_json_ld", False),
            "5_cleaned_content_preview": content[:1500] + ("..." if len(content) > 1500 else ""),
            "6_gemini_model": settings.GEMINI_MODEL,
            "7_gemini_call_count": attempts,
            "8_token_usage": total_tokens,
            "9_gemini_returned_counts": counts,
            "10_validation_results": {"passed_completeness": is_complete},
            "11_records_before_after_normalization": "Same (no aggressive pruning implemented)",
            "12_records_written": {
                "category_item": len(cat_items),
                "item_variant": len(item_vars),
                "item_attributes": len(item_attrs),
                "attribute_options": len(attr_opts)
            }
        }
        
        debug_path = os.path.join(output_dir, "debug_report.json")
        with open(debug_path, "w", encoding="utf-8") as f:
            json.dump(debug_report, f, indent=2)
            
        file_paths.append(debug_path)
        
        if not is_complete:
            raise ValueError("Failed to extract a materially complete menu after maximum attempts. Check debug_report.json.")
            
        return ProcessMenuResponse(
            success=True,
            job_id=output_dir.split("/")[-1] if "/" in output_dir else output_dir.split("\\")[-1],
            output_dir=output_dir,
            files=file_paths,
            token_usage=total_tokens,
            extraction_method=method,
            message=f"Successfully extracted {len(cat_items)} items. Debug report generated."
        )

    except Exception as e:
        logger.error(f"Error processing menu: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

import pandas as pd
from typing import List, Tuple
from app.models.output import CategoryItemOutput, ItemVariantOutput, ItemAttributeOutput, AttributeOptionOutput
import os
import uuid
import logging

logger = logging.getLogger(__name__)

def generate_outputs(
    cat_items: List[CategoryItemOutput], 
    item_vars: List[ItemVariantOutput], 
    item_attrs: List[ItemAttributeOutput], 
    attr_opts: List[AttributeOptionOutput]
) -> Tuple[str, List[str]]:
    """
    Generates the 4 CSVs and 1 Excel file.
    Returns (output_dir, [file_paths]).
    """
    job_id = str(uuid.uuid4())[:8]
    output_dir = os.path.join("output", job_id)
    os.makedirs(output_dir, exist_ok=True)
    
    # Ensure empty dataframes have correct headers using model field aliases
    cat_cols = [f.alias or name for name, f in CategoryItemOutput.model_fields.items()]
    var_cols = [f.alias or name for name, f in ItemVariantOutput.model_fields.items()]
    attr_cols = [f.alias or name for name, f in ItemAttributeOutput.model_fields.items()]
    opt_cols = [f.alias or name for name, f in AttributeOptionOutput.model_fields.items()]
    
    df_cat = pd.DataFrame([m.model_dump(by_alias=True) for m in cat_items], columns=cat_cols)
    df_var = pd.DataFrame([m.model_dump(by_alias=True) for m in item_vars], columns=var_cols)
    df_attr = pd.DataFrame([m.model_dump(by_alias=True) for m in item_attrs], columns=attr_cols)
    df_opt = pd.DataFrame([m.model_dump(by_alias=True) for m in attr_opts], columns=opt_cols)
    
    # Export CSVs
    csv_paths = [
        os.path.join(output_dir, "category_item.csv"),
        os.path.join(output_dir, "item_variant.csv"),
        os.path.join(output_dir, "item_attributes.csv"),
        os.path.join(output_dir, "attribute_options.csv")
    ]
    
    df_cat.to_csv(csv_paths[0], index=False, encoding="utf-8")
    df_var.to_csv(csv_paths[1], index=False, encoding="utf-8")
    df_attr.to_csv(csv_paths[2], index=False, encoding="utf-8")
    df_opt.to_csv(csv_paths[3], index=False, encoding="utf-8")
    
    # Export Excel
    excel_path = os.path.join(output_dir, "menu_output.xlsx")
    with pd.ExcelWriter(excel_path, engine="openpyxl") as writer:
        df_cat.to_excel(writer, sheet_name="category_item", index=False)
        df_var.to_excel(writer, sheet_name="item_variant", index=False)
        df_attr.to_excel(writer, sheet_name="item_attributes", index=False)
        df_opt.to_excel(writer, sheet_name="attribute_options", index=False)
        
        # Freeze headers for readability
        for sheet_name in writer.sheets:
            worksheet = writer.sheets[sheet_name]
            worksheet.freeze_panes = "A2"
            
    all_files = csv_paths + [excel_path]
    return output_dir, all_files

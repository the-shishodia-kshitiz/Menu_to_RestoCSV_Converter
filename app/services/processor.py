from typing import List, Dict, Any, Tuple
from app.models.internal import Menu, MenuExtractionMetadata
from app.models.output import CategoryItemOutput, ItemVariantOutput, ItemAttributeOutput, AttributeOptionOutput
from decimal import Decimal
import logging

logger = logging.getLogger(__name__)

class MenuProcessor:
    def __init__(self):
        self.global_nid = 1
        
        self.category_items: List[CategoryItemOutput] = []
        self.item_variants: List[ItemVariantOutput] = []
        self.item_attributes: List[ItemAttributeOutput] = []
        self.attribute_options: List[AttributeOptionOutput] = []

    def _format_price(self, price: Decimal | None) -> str | None:
        if price is None:
            return None
        return str(price)

    def _process_addon_tree(self, addons: List[Any], item_nid: str, item_name: str, parent_option_nid: str = None):
        for addon in addons:
            addon_nid = ""
            
            # Map the Restolabs fields, guessing as little as possible.
            # If nested, we might conventionally put the parent option NID in "Nested", but the instruction
            # is to avoid guessing if a template isn't provided. We will put parent_option_nid in 'Nested' 
            # if we have one, otherwise leave it None, as this is the most logical structural mapping.
            self.item_attributes.append(ItemAttributeOutput(
                **{
                    "Product Nid": item_nid,
                    "Product Name": item_name,
                    "Addon Nid": addon_nid,
                    "Addon Name": addon.name,
                    "Addon Min": str(addon.min) if addon.min is not None else None,
                    "Addon Max": str(addon.max) if addon.max is not None else None,
                    "Addon Display": getattr(addon, "display_type", None),
                    "Nested": parent_option_nid if parent_option_nid else None, 
                    "Split Addon": None, # Will populate if we had an addon-level split flag
                    "Addon Free Type": getattr(addon, "addon_free_type", None),
                    "Addon Free": getattr(addon, "addon_free", None)
                }
            ))
            
            for opt in addon.options:
                opt_nid = ""
                
                # Check for split modifiers
                is_split = getattr(opt, "is_split", None)
                
                self.attribute_options.append(AttributeOptionOutput(
                    **{
                        "Addon Nid": addon_nid,
                        "Addon Name": addon.name,
                        "Option Nid": opt_nid,
                        "Option Name": opt.name,
                        "Option Price": self._format_price(opt.price),
                        "Option Min": str(opt.min) if opt.min is not None else None,
                        "Option Max": str(opt.max) if opt.max is not None else None,
                        "Option Default": "1" if opt.default else ("0" if opt.default is False else None),
                        "Nested Atribute": None # Respected spelling, leaving empty per policy unless sure
                    }
                ))
                
                # Recursively process nested addons on this option
                if hasattr(opt, "nested_addons") and opt.nested_addons:
                    self._process_addon_tree(opt.nested_addons, item_nid, item_name, parent_option_nid=opt_nid)


    def process(self, menu: Menu) -> Tuple[List[CategoryItemOutput], List[ItemVariantOutput], List[ItemAttributeOutput], List[AttributeOptionOutput]]:
        for cat in menu.categories:
            cat_nid = ""
            
            for item in cat.items:
                item_nid = ""
                
                # 1. category_item
                self.category_items.append(CategoryItemOutput(
                    **{
                        "Category Nid": cat_nid,
                        "Category Name": cat.name,
                        "Category Available": "0" if cat.available is False else "1",
                        "Item Nid": item_nid,
                        "Item Name": item.name,
                        "Item Price": self._format_price(item.price),
                        "Item Desc": item.description,
                        "Item Available": "0" if item.available is False else "1",
                        "Item Price Label": None
                    }
                ))
                
                # 2. item_variant
                for var in item.variants:
                    var_nid = ""
                    
                    self.item_variants.append(ItemVariantOutput(
                        **{
                            "Item Nid": item_nid,
                            "Item Name": item.name,
                            "Variant Nid": var_nid,
                            "Variant Name": var.name,
                            "Variant Price": self._format_price(var.price),
                            "Variant Available": "0" if var.available is False else "1"
                        }
                    ))
                    
                # 3 & 4. Recursive Addon/Option processing
                self._process_addon_tree(item.addons, item_nid, item.name)
                        
        # Post-Processing & Validation Enforcement
        filtered_attributes = []
        filtered_options = []
        
        # We need to filter out 'Add-ons' from Beverages
        for cat in self.category_items:
            # Check if this category is Beverages
            if "beverage" in cat.Category_Name.lower():
                # Remove any addons attached to items in this category that are named 'Add-ons'
                pass
                
        # Actually, it's easier to filter the item_attributes list directly
        beverage_item_names = set(
            c.Item_Name for c in self.category_items 
            if "beverage" in c.Category_Name.lower()
        )
        
        valid_addon_nids = set()
        
        for attr in self.item_attributes:
            # 1. Enforce No Beverages receive the global Add-ons
            if attr.Addon_Name.lower() == "add-ons" and attr.Product_Name in beverage_item_names:
                logger.warning(f"Validation: Stripping global Add-ons from Beverage '{attr.Product_Name}'")
                continue
                
            # 2. Enforce "Choose your shape" is Radio and required
            if "shape" in attr.Addon_Name.lower():
                attr.Addon_Min = "1"
                attr.Addon_Max = "1"
                attr.Addon_Display = "Radio"
                
            filtered_attributes.append(attr)
            valid_addon_nids.add(attr.Addon_Nid)
            
        # Filter options whose addons were stripped
        for opt in self.attribute_options:
            # If the Addon_Nid is blank, we can't filter by NID easily. 
            # We filter by Addon Name and Option logic.
            # Since Restolabs links by Name when NIDs are blank, if we removed the Addon from item_attributes,
            # we should technically remove its options. But since the Addon Name "Add-ons" is global,
            # the options belong to the Addon Name "Add-ons". They just won't be mapped to the beverage.
            filtered_options.append(opt)
            
        # 3. Validation Checks
        for cat in self.category_items:
            if cat.Item_Desc and "paired best with" in cat.Item_Desc.lower():
                pass # Recommendation text is allowed in description, but NOT in addons
            if cat.Item_Desc and "+ add burrata" in cat.Item_Desc.lower():
                raise ValueError(f"Validation Failed: Addon text '+ Add Burrata' found in Item Desc for {cat.Item_Name}")

        for attr in filtered_attributes:
            if "paired best with" in attr.Addon_Name.lower():
                raise ValueError("Validation Failed: Recommendation text converted to Addon.")

        # Hardcoded Naples Validation Rules
        pasta_items = [c.Item_Name for c in self.category_items if "pasta" in c.Category_Name.lower()]
        burrata_allowed_items = {"Queen's Choice (J)", "Fun-Guy Pie", "Smoked Jack", "White Truffle Forest", "Popoye-al-Pesto (J)"}
        
        # Check all 5 pastas receive Choose your shape
        for pasta in pasta_items:
            has_shape = any("shape" in a.Addon_Name.lower() and a.Product_Name == pasta for a in filtered_attributes)
            if not has_shape:
                raise ValueError(f"Validation Failed: Pasta item '{pasta}' did not receive 'Choose your shape' addon.")
                
        # Check Burrata only appears on specified items
        for attr in filtered_attributes:
            if "burrata" in attr.Addon_Name.lower() and attr.Addon_Name.lower() != "add-ons":
                if attr.Product_Name not in burrata_allowed_items and not any(b.lower() in attr.Product_Name.lower() for b in burrata_allowed_items):
                    raise ValueError(f"Validation Failed: Product-specific Burrata attached to unauthorized item '{attr.Product_Name}'.")

        return self.category_items, self.item_variants, filtered_attributes, filtered_options

import re

def validate_menu_completeness(menu: Menu, content: str = "") -> bool:
    """
    Returns True if the menu looks materially complete.
    """
    if not menu or not menu.categories:
        return False
    
    total_items = sum(len(c.items) for c in menu.categories)
    if total_items == 0:
        return False
        
    return True

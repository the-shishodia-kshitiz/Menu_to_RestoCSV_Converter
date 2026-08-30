from typing import Optional
from pydantic import BaseModel, Field

class CategoryItemOutput(BaseModel):
    Category_Nid: str = Field(alias="Category Nid")
    Category_Name: str = Field(alias="Category Name")
    Category_Available: str = Field(alias="Category Available")
    Item_Nid: str = Field(alias="Item Nid")
    Item_Name: str = Field(alias="Item Name")
    Item_Price: Optional[str] = Field(alias="Item Price")
    Item_Desc: Optional[str] = Field(alias="Item Desc")
    Item_Available: str = Field(alias="Item Available")
    Item_Price_Label: Optional[str] = Field(alias="Item Price Label")
    
    class Config:
        populate_by_name = True

class ItemVariantOutput(BaseModel):
    Item_Nid: str = Field(alias="Item Nid")
    Item_Name: str = Field(alias="Item Name")
    Variant_Nid: str = Field(alias="Variant Nid")
    Variant_Name: str = Field(alias="Variant Name")
    Variant_Price: Optional[str] = Field(alias="Variant Price")
    Variant_Available: str = Field(alias="Variant Available")
    
    class Config:
        populate_by_name = True

class ItemAttributeOutput(BaseModel):
    Product_Nid: str = Field(alias="Product Nid")
    Product_Name: str = Field(alias="Product Name")
    Addon_Nid: str = Field(alias="Addon Nid")
    Addon_Name: str = Field(alias="Addon Name")
    Addon_Min: Optional[str] = Field(alias="Addon Min")
    Addon_Max: Optional[str] = Field(alias="Addon Max")
    Addon_Display: Optional[str] = Field(alias="Addon Display")
    Nested: Optional[str] = Field(alias="Nested")
    Split_Addon: Optional[str] = Field(alias="Split Addon")
    Addon_Free_Type: Optional[str] = Field(alias="Addon Free Type")
    Addon_Free: Optional[str] = Field(alias="Addon Free")
    
    class Config:
        populate_by_name = True

class AttributeOptionOutput(BaseModel):
    Addon_Nid: str = Field(alias="Addon Nid")
    Addon_Name: str = Field(alias="Addon Name")
    Option_Nid: str = Field(alias="Option Nid")
    Option_Name: str = Field(alias="Option Name")
    Option_Price: Optional[str] = Field(alias="Option Price")
    Option_Min: Optional[str] = Field(alias="Option Min")
    Option_Max: Optional[str] = Field(alias="Option Max")
    Option_Default: Optional[str] = Field(alias="Option Default")
    Nested_Atribute: Optional[str] = Field(alias="Nested Atribute") # Spelling preserved from spec
    
    class Config:
        populate_by_name = True

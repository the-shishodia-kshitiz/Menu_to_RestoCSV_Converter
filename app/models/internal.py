from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from decimal import Decimal
from datetime import datetime

class Option(BaseModel):
    name: str = Field(description="Name of the option")
    price: Optional[Decimal] = Field(default=None, description="Price of the option, if any")
    min: Optional[int] = Field(default=None, description="Minimum allowed selection")
    max: Optional[int] = Field(default=None, description="Maximum allowed selection")
    default: Optional[bool] = Field(default=None, description="Is this option selected by default?")
    is_split: Optional[bool] = Field(default=None, description="True if this is a split modifier (e.g. half/half)")
    nested_addons: List['Addon'] = Field(default_factory=list, description="Nested addons available if this option is selected")
    warnings: List[str] = Field(default_factory=list, description="Internal warnings for ambiguous options")

class Addon(BaseModel):
    name: str = Field(description="Name of the add-on group")
    min: Optional[int] = Field(default=None, description="Minimum options to select")
    max: Optional[int] = Field(default=None, description="Maximum options to select")
    display_type: Optional[str] = Field(default=None, description="Addon display type if specified (e.g., Checkbox, Radio)")
    addon_free_type: Optional[str] = Field(default=None, description="Type of free addon rule")
    addon_free: Optional[str] = Field(default=None, description="Free addon value/quantity")
    options: List[Option] = Field(default_factory=list, description="List of options in this add-on")
    warnings: List[str] = Field(default_factory=list, description="Internal warnings for ambiguous add-ons")

Option.model_rebuild()

class Variant(BaseModel):
    name: str = Field(description="Name of the variant (e.g. Small, Medium)")
    price: Optional[Decimal] = Field(default=None, description="Price of the variant")
    available: bool = Field(default=True, description="Availability of the variant. True unless marked sold out.")
    warnings: List[str] = Field(default_factory=list, description="Internal warnings for ambiguous variants")

class MenuItem(BaseModel):
    name: str = Field(description="Name of the item")
    price: Optional[Decimal] = Field(default=None, description="Price of the item")
    description: str = Field(default="", description="Description of the item. Use empty string if none.")
    available: bool = Field(default=True, description="Availability of the item. True unless marked sold out.")
    variants: List[Variant] = Field(default_factory=list, description="List of variants for this item")
    addons: List[Addon] = Field(default_factory=list, description="List of add-ons for this item")
    warnings: List[str] = Field(default_factory=list, description="Internal warnings for ambiguous items")

class Category(BaseModel):
    name: str = Field(description="Name of the category")
    description: str = Field(default="", description="Description of the category. Use empty string if none.")
    available: bool = Field(default=True, description="Availability of the category. True unless marked sold out.")
    items: List[MenuItem] = Field(default_factory=list, description="List of items in this category")

class MenuExtractionMetadata(BaseModel):
    source_url: str
    processing_timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    extraction_method: str = Field(default="http", description="Method used to fetch the menu")
    gemini_model: str = Field(default="")
    gemini_call_count: int = Field(default=0)
    input_tokens: int = Field(default=0)
    output_tokens: int = Field(default=0)
    total_tokens: int = Field(default=0)
    warnings: List[str] = Field(default_factory=list, description="Global extraction warnings")

class Menu(BaseModel):
    categories: List[Category] = Field(default_factory=list, description="Categories in the menu")
    metadata: Optional[MenuExtractionMetadata] = None

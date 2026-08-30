import pytest
from app.models.internal import Menu, Category, MenuItem, Variant, Addon, Option
from app.services.processor import MenuProcessor
from decimal import Decimal

def test_processor_logic():
    menu = Menu(
        categories=[
            Category(
                name="Pizzas",
                items=[
                    MenuItem(
                        name="Margherita",
                        price=Decimal("199.00"),
                        variants=[
                            Variant(name="Small", price=Decimal("199.00")),
                            Variant(name="Medium", price=Decimal("299.00"))
                        ],
                        addons=[
                            Addon(
                                name="Extra Cheese",
                                options=[
                                    Option(name="Mozzarella", price=Decimal("40.00"))
                                ]
                            )
                        ]
                    )
                ]
            )
        ]
    )
    
    processor = MenuProcessor()
    cat_items, item_vars, item_attrs, attr_opts = processor.process(menu)
    
    assert len(cat_items) == 1
    assert cat_items[0].Category_Name == "Pizzas"
    assert cat_items[0].Item_Name == "Margherita"
    assert cat_items[0].Item_Price == "199.00"
    
    assert len(item_vars) == 2
    assert item_vars[0].Variant_Name == "Small"
    assert item_vars[0].Variant_Price == "199.00"
    assert item_vars[1].Variant_Name == "Medium"
    
    assert len(item_attrs) == 1
    assert item_attrs[0].Addon_Name == "Extra Cheese"
    
    assert len(attr_opts) == 1
    assert attr_opts[0].Option_Name == "Mozzarella"
    assert attr_opts[0].Option_Price == "40.00"

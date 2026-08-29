"""
Warehouse Packaging SKU Catalog & Fragility Matrix.
Manages SKU master profiles with material properties, crush limits, recommended grippers, and dimensions.
"""
from typing import Any, Dict, List, Optional

SKU_CATALOG: List[Dict[str, Any]] = [
    {
        "sku_id": "SKU-AMZ-0101",
        "name": "Corrugated Shipping Box (Size 4B)",
        "category": "Standard E-Commerce Parcel",
        "material": "corrugated_cardboard",
        "mass_kg": 1.45,
        "friction_coefficient": 0.52,
        "elasticity_modulus_mpa": 16.0,
        "yield_crush_force_n": 120.0,
        "width_mm": 180.0,
        "height_mm": 240.0,
        "contact_area_cm2": 24.0,
        "recommended_gripper": "2_finger_parallel_silicone",
        "fragility_class": "Medium Resilience"
    },
    {
        "sku_id": "SKU-GLS-0204",
        "name": "Organic Cold-Pressed Olive Oil (Glass Bottle)",
        "category": "Fragile Liquids & Glassware",
        "material": "glass_ceramic",
        "mass_kg": 0.95,
        "friction_coefficient": 0.24,
        "elasticity_modulus_mpa": 65000.0,
        "yield_crush_force_n": 280.0,
        "width_mm": 75.0,
        "height_mm": 260.0,
        "contact_area_cm2": 14.0,
        "recommended_gripper": "3_finger_adaptive_soft",
        "fragility_class": "High Slip Risk (Low Friction)"
    },
    {
        "sku_id": "SKU-EGG-0309",
        "name": "Fresh Organic Eggs (Molded Pulp 12-Pack)",
        "category": "Ultra-Delicate Perishables",
        "material": "molded_pulp",
        "mass_kg": 0.68,
        "friction_coefficient": 0.62,
        "elasticity_modulus_mpa": 6.5,
        "yield_crush_force_n": 32.0,
        "width_mm": 110.0,
        "height_mm": 70.0,
        "contact_area_cm2": 32.0,
        "recommended_gripper": "3_finger_adaptive_soft",
        "fragility_class": "Critical Crush Vulnerability (< 32 N)"
    },
    {
        "sku_id": "SKU-CAN-0412",
        "name": "Sparkling Mineral Water (Aluminum 24-Can Tray)",
        "category": "Heavy Beverage Multipack",
        "material": "shrink_wrapped_bundle",
        "mass_kg": 8.60,
        "friction_coefficient": 0.42,
        "elasticity_modulus_mpa": 28.0,
        "yield_crush_force_n": 160.0,
        "width_mm": 260.0,
        "height_mm": 130.0,
        "contact_area_cm2": 45.0,
        "recommended_gripper": "vacuum_hybrid_suction",
        "fragility_class": "Heavy Dynamic Inertia"
    },
    {
        "sku_id": "SKU-ELC-0518",
        "name": "Noise-Cancelling Wireless Headphones (Retail Box)",
        "category": "Consumer Electronics",
        "material": "polypropylene_film",
        "mass_kg": 0.42,
        "friction_coefficient": 0.32,
        "elasticity_modulus_mpa": 280.0,
        "yield_crush_force_n": 95.0,
        "width_mm": 190.0,
        "height_mm": 220.0,
        "contact_area_cm2": 18.0,
        "recommended_gripper": "2_finger_parallel_silicone",
        "fragility_class": "Premium Glossy Surface"
    }
]

def get_all_skus() -> List[Dict[str, Any]]:
    return SKU_CATALOG

def add_new_sku(sku_data: Dict[str, Any]) -> Dict[str, Any]:
    sku_id = f"SKU-CUST-{1000 + len(SKU_CATALOG) + 1}"
    record = {
        "sku_id": sku_id,
        "name": sku_data.get("name", "Custom SKU"),
        "category": sku_data.get("category", "General Warehouse Goods"),
        "material": sku_data.get("material", "corrugated_cardboard"),
        "mass_kg": float(sku_data.get("mass_kg", 1.0)),
        "friction_coefficient": float(sku_data.get("friction_coefficient", 0.45)),
        "elasticity_modulus_mpa": float(sku_data.get("elasticity_modulus_mpa", 15.0)),
        "yield_crush_force_n": float(sku_data.get("yield_crush_force_n", 100.0)),
        "width_mm": float(sku_data.get("width_mm", 100.0)),
        "height_mm": float(sku_data.get("height_mm", 150.0)),
        "contact_area_cm2": float(sku_data.get("contact_area_cm2", 20.0)),
        "recommended_gripper": sku_data.get("recommended_gripper", "2_finger_parallel_silicone"),
        "fragility_class": sku_data.get("fragility_class", "Standard Logistics Profile")
    }
    SKU_CATALOG.insert(0, record)
    return {"success": True, "message": f"SKU '{record['name']}' ({sku_id}) added to catalog!", "sku": record}

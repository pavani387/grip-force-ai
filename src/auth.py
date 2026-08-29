"""
Role-Based Access Control for Warehouse Robotics Operations.
Roles: SUPERVISOR (Engineering/Admin), OPERATOR (Arm Technician), PACKAGING_ADMIN (SKU Manager).
Credentials hashed via SHA-256 with secure authentication.
"""
from datetime import datetime
import hashlib
from typing import Any, Dict, List, Optional

USERS_DATABASE: Dict[str, Dict[str, Any]] = {
    "admin": {
        "username": "admin",
        "password_hash": hashlib.sha256("admin123".encode()).hexdigest(),
        "role": "SUPERVISOR",
        "full_name": "Dr. Marcus Vance, Robotics Lead",
        "email": "m.vance@warehouse-robotics.ai",
        "facility_zone": "Robotic Fulfillment Cell A-1",
        "created_at": "2026-08-01 08:00",
        "active": True
    },
    "operator": {
        "username": "operator",
        "password_hash": hashlib.sha256("operator123".encode()).hexdigest(),
        "role": "OPERATOR",
        "full_name": "Sarah Connor, Lead Arm Technician",
        "email": "s.connor@warehouse-robotics.ai",
        "facility_zone": "High-Speed Picking Cell 4",
        "created_at": "2026-08-01 08:30",
        "active": True
    },
    "packaging_admin": {
        "username": "packaging_admin",
        "password_hash": hashlib.sha256("packaging123".encode()).hexdigest(),
        "role": "PACKAGING_ADMIN",
        "full_name": "David Chen, Packaging Engineer",
        "email": "d.chen@warehouse-robotics.ai",
        "facility_zone": "Inbound SKU Profiling Lab",
        "created_at": "2026-08-01 09:00",
        "active": True
    }
}


def authenticate_user(username: str, password: str) -> Dict[str, Any]:
    uname = username.strip().lower()
    user = USERS_DATABASE.get(uname)
    if not user:
        return {"authenticated": False, "error": "Invalid username or password."}

    pwd_hash = hashlib.sha256(password.strip().encode()).hexdigest()
    if user["password_hash"] != pwd_hash:
        return {"authenticated": False, "error": "Invalid username or password."}

    if not user.get("active", True):
        return {"authenticated": False, "error": "Account Deactivated: Operator access disabled by Supervisor."}

    return {
        "authenticated": True,
        "user": {
            "username": user["username"],
            "role": user["role"],
            "full_name": user["full_name"],
            "email": user.get("email", ""),
            "facility_zone": user.get("facility_zone", "Cell #1"),
            "active": user.get("active", True),
            "token": f"ROBO-TOKEN-{uname}-{int(datetime.now().timestamp())}"
        }
    }


def create_system_user(
    supervisor_username: str,
    new_username: str,
    new_password: str,
    full_name: str,
    role: str = "OPERATOR",
    email: str = "",
    facility_zone: str = "Picking Zone B"
) -> Dict[str, Any]:
    sup = USERS_DATABASE.get(supervisor_username.strip().lower())
    if not sup or sup.get("role") != "SUPERVISOR":
        return {"success": False, "error": "Unauthorized: Only Robotics Supervisor can provision new accounts."}

    uname = new_username.strip().lower()
    if not uname or not new_password:
        return {"success": False, "error": "Username and password are required."}

    if uname in USERS_DATABASE:
        return {"success": False, "error": f"Username '{uname}' already exists."}

    USERS_DATABASE[uname] = {
        "username": uname,
        "password_hash": hashlib.sha256(new_password.strip().encode()).hexdigest(),
        "role": role.upper(),
        "full_name": full_name or uname.title(),
        "email": email or f"{uname}@warehouse-robotics.ai",
        "facility_zone": facility_zone,
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "active": True
    }
    return {
        "success": True,
        "message": f"Account for '{full_name}' ({uname} - {role}) created successfully!",
        "user": {"username": uname, "role": role.upper(), "full_name": full_name, "facility_zone": facility_zone}
    }


def list_all_users(supervisor_username: str) -> Dict[str, Any]:
    sup = USERS_DATABASE.get(supervisor_username.strip().lower())
    if not sup or sup.get("role") != "SUPERVISOR":
        return {"success": False, "error": "Unauthorized"}
    users_list = []
    for uname, u in USERS_DATABASE.items():
        users_list.append({
            "username": u["username"],
            "role": u["role"],
            "full_name": u["full_name"],
            "email": u.get("email", ""),
            "facility_zone": u.get("facility_zone", ""),
            "created_at": u.get("created_at", ""),
            "active": u.get("active", True)
        })
    return {"success": True, "users": users_list}


def toggle_user_active(supervisor_username: str, target_username: str, active: bool) -> Dict[str, Any]:
    sup = USERS_DATABASE.get(supervisor_username.strip().lower())
    if not sup or sup.get("role") != "SUPERVISOR":
        return {"success": False, "error": "Unauthorized"}
    target = USERS_DATABASE.get(target_username.strip().lower())
    if not target:
        return {"success": False, "error": f"User '{target_username}' not found."}
    target["active"] = bool(active)
    return {"success": True, "message": f"User '{target_username}' status updated to {'Active' if active else 'Deactivated'}.", "active": target["active"]}


def change_user_password(username: str, old_password: str, new_password: str) -> Dict[str, Any]:
    uname = username.strip().lower()
    user = USERS_DATABASE.get(uname)
    if not user:
        return {"success": False, "error": "User account not found."}
    old_hash = hashlib.sha256(old_password.strip().encode()).hexdigest()
    if user["password_hash"] != old_hash:
        return {"success": False, "error": "Incorrect current password."}
    if len(new_password.strip()) < 6:
        return {"success": False, "error": "New password must be at least 6 characters."}
    user["password_hash"] = hashlib.sha256(new_password.strip().encode()).hexdigest()
    return {"success": True, "message": f"Password for '{user['full_name']}' updated successfully!"}

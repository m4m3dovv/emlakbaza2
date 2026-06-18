#!/usr/bin/env python3
"""
Test məlumatları əlavə etmək üçün script.
docker compose exec bot python scripts/seed_data.py
"""

import asyncio
import os
from datetime import datetime
from passlib.context import CryptContext

from database.connection import async_session, init_db
from models.user import User, UserRole
from models.owner import Owner
from models.property import Property, PropertyType, PropertyStatus
from utils.calculations import calculate_per_m2, calculate_per_sot

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

async def seed():
    await init_db()
    
    async with async_session() as db:
        # Create Super Admin
        admin_exists = await db.execute(
            select(User).where(User.phone == "+994501234567")
        )
        if not admin_exists.scalar_one_or_none():
            admin = User(
                telegram_id=999999999,
                full_name="Super Admin",
                phone="+994501234567",
                company="Makler Pro",
                pin_hash=pwd_context.hash("123456"),
                role=UserRole.SUPER_ADMIN,
                is_active=True
            )
            db.add(admin)
            await db.flush()
            print("✅ Super Admin yaradıldı (PIN: 123456)")
        
        # Makler
        makler = User(
            telegram_id=123456789,
            full_name="Elnur Məmmədov",
            phone="+994502223344",
            company="Əmlak Evi",
            pin_hash=pwd_context.hash("1122"),
            role=UserRole.MAKLER,
            is_active=True
        )
        db.add(makler)
        await db.flush()
        
        # Owners
        owners = [
            Owner(full_name="Rəşad Əliyev", primary_phone="+994501112233", whatsapp="+994501112233"),
            Owner(full_name="Aynur Həsənova", primary_phone="+994551234567", secondary_phone="+994701234567"),
            Owner(full_name="Vüqar Qasımov", primary_phone="+994771112233"),
        ]
        for o in owners:
            db.add(o)
        await db.flush()
        
        # Properties
        props = [
            {
                "property_type": PropertyType.BINAMANZIL,
                "rayon": "Yasamal",
                "qesebe": "Qızıldaş",
                "unvan": "Həsən Əliyev küç. 45",
                "otaq_sayi": 3,
                "umumi_sahe": 98,
                "qiymet": 185000,
                "kompleks_adi": "Yasamal Residence",
                "mertbe": 7,
                "bina_mertbe": 16,
                "temir_veziyyeti": "Yaxşı",
                "lift": True,
                "kupca": True,
                "ipotek": True,
                "owner_id": owners[0].id,
                "user_id": makler.id,
            },
            {
                "property_type": PropertyType.HEYET_EVI,
                "rayon": "Xırdalan",
                "unvan": "Əhməd Rəcəbov küç. 12",
                "otaq_sayi": 4,
                "umumi_sahe": 145,
                "torpaq_sahe": 450,
                "qiymet": 295000,
                "mertbe_sayi": 2,
                "sened_novu": "Kupça",
                "temir_veziyyeti": "Təmirli",
                "owner_id": owners[1].id,
                "user_id": makler.id,
            },
            {
                "property_type": PropertyType.TORPAQ,
                "rayon": "Abşeron",
                "unvan": "Qızıldaş kəndi",
                "sot_sahe": 18.5,
                "qiymet": 82000,
                "teyinat": "Yaşayış",
                "sened_novu": "Mülkiyyət",
                "owner_id": owners[2].id,
                "user_id": makler.id,
            },
            {
                "property_type": PropertyType.OBYEKT,
                "rayon": "Nərimanov",
                "unvan": "Təbriz küç. 88",
                "umumi_sahe": 65,
                "qiymet": 145000,
                "obyekt_novu": "Mağaza",
                "teyinat": "Ticarət",
                "owner_id": owners[0].id,
                "user_id": makler.id,
            },
        ]
        
        for p_data in props:
            p = Property(
                uuid=str(uuid.uuid4()),
                user_id=p_data["user_id"],
                owner_id=p_data["owner_id"],
                property_type=p_data["property_type"],
                rayon=p_data["rayon"],
                qesebe=p_data.get("qesebe"),
                unvan=p_data["unvan"],
                otaq_sayi=p_data.get("otaq_sayi"),
                umumi_sahe=p_data.get("umumi_sahe"),
                sot_sahe=p_data.get("sot_sahe"),
                qiymet=p_data["qiymet"],
                kompleks_adi=p_data.get("kompleks_adi"),
                mertbe=p_data.get("mertbe"),
                bina_mertbe=p_data.get("bina_mertbe"),
                temir_veziyyeti=p_data.get("temir_veziyyeti"),
                lift=p_data.get("lift", False),
                kupca=p_data.get("kupca", False),
                ipotek=p_data.get("ipotek", False),
                torpaq_sahe=p_data.get("torpaq_sahe"),
                mertbe_sayi=p_data.get("mertbe_sayi"),
                sened_novu=p_data.get("sened_novu"),
                obyekt_novu=p_data.get("obyekt_novu"),
                teyinat=p_data.get("teyinat"),
                status=PropertyStatus.SATILIR,
                added_by_name=makler.full_name,
            )
            
            # Calculate
            if p.umumi_sahe:
                p.qiymet_per_m2 = calculate_per_m2(p.qiymet, p.umumi_sahe)
            if p.sot_sahe:
                p.qiymet_per_sot = calculate_per_sot(p.qiymet, p.sot_sahe)
            
            db.add(p)
        
        await db.commit()
        print("✅ Test məlumatları uğurla əlavə edildi!")
        print("   - 1 Super Admin (PIN: 123456)")
        print("   - 1 Makler (PIN: 1122)")
        print("   - 3 Sahib")
        print("   - 4 Əmlak")

if __name__ == "__main__":
    import uuid
    from sqlalchemy import select
    asyncio.run(seed())

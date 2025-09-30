from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import json

from database import get_db, PasswordEntryDB
from models import (
    PasswordEntryCreate,
    PasswordEntryResponse,
    PasswordEntryUpdate,
    DecryptRequest,
    EncryptDecryptResponse,
)
from crypt_func import crypto_vault

app = FastAPI(
    title="Crypto Password Manager API",
    description="Secure password manager with encryption",
    version="1.0.0",
)

# Временное хранилище для мастер-пароля
temp_master_password = None


@app.post("/setup/master-password", response_model=EncryptDecryptResponse)
async def setup_master_password(request: DecryptRequest):
    """
    Установка мастер-пароля
    """
    global temp_master_password
    if len(request.master_password) < 8:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Master password must be at least 8 characters long",
        )

    temp_master_password = request.master_password
    return EncryptDecryptResponse(
        success=True, message="Master password set successfully"
    )


@app.post("/entries/", response_model=PasswordEntryResponse)
async def create_password_entry(
    entry: PasswordEntryCreate, db: Session = Depends(get_db)
):
    """
    Создание новой зашифрованной записи
    """
    global temp_master_password
    if not temp_master_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Master password not set. Please call /setup/master-password first",
        )

    try:
        # Шифруем данные
        encrypted_data = crypto_vault(temp_master_password, entry.data)

        # Сохраняем в базу
        db_entry = PasswordEntryDB(
            title=entry.title,
            encrypted_data=json.dumps(encrypted_data),
            tags=entry.tags,
        )

        db.add(db_entry)
        db.commit()
        db.refresh(db_entry)

        return PasswordEntryResponse(
            id=db_entry.id,
            title=db_entry.title,
            data=entry.data,
            tags=db_entry.tags,
            created_at=db_entry.created_at,
            updated_at=db_entry.updated_at,
        )

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating entry: {str(e)}",
        )


@app.get("/entries/", response_model=List[PasswordEntryResponse])
async def get_all_entries(db: Session = Depends(get_db)):
    """
    Получение списка всех записей (без расшифрованных данных)
    """
    entries = db.query(PasswordEntryDB).all()

    response_entries = []
    for entry in entries:
        response_entries.append(
            PasswordEntryResponse(
                id=entry.id,
                title=entry.title,
                data={
                    "message": "Data is encrypted. Use /entries/{id}/decrypt to decrypt"
                },
                tags=entry.tags,
                created_at=entry.created_at,
                updated_at=entry.updated_at,
            )
        )

    return response_entries


@app.get("/entries/{entry_id}", response_model=PasswordEntryResponse)
async def get_entry(entry_id: int, db: Session = Depends(get_db)):
    """
    Получение конкретной записи по ID (без расшифрованных данных)
    """
    entry = db.query(PasswordEntryDB).filter(PasswordEntryDB.id == entry_id).first()
    if not entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Entry not found"
        )

    return PasswordEntryResponse(
        id=entry.id,
        title=entry.title,
        data={"message": "Data is encrypted. Use /entries/{id}/decrypt to decrypt"},
        tags=entry.tags,
        created_at=entry.created_at,
        updated_at=entry.updated_at,
    )


@app.post("/entries/{entry_id}/decrypt", response_model=EncryptDecryptResponse)
async def decrypt_entry(
    entry_id: int, request: DecryptRequest, db: Session = Depends(get_db)
):
    """
    Расшифровка конкретной записи
    """
    entry = db.query(PasswordEntryDB).filter(PasswordEntryDB.id == entry_id).first()
    if not entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Entry not found"
        )

    try:
        encrypted_package = json.loads(entry.encrypted_data)
        decrypted_data = crypto_vault(
            request.master_password, encrypted_package=encrypted_package
        )

        return EncryptDecryptResponse(
            success=True, data=decrypted_data, message="Data decrypted successfully"
        )

    except ValueError as e:
        return EncryptDecryptResponse(
            success=False, error=str(e), message="Decryption failed"
        )


@app.put("/entries/{entry_id}", response_model=PasswordEntryResponse)
async def update_entry(
    entry_id: int, entry_update: PasswordEntryUpdate, db: Session = Depends(get_db)
):
    """
    Обновление записи
    """
    global temp_master_password
    if not temp_master_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Master password not set"
        )

    db_entry = db.query(PasswordEntryDB).filter(PasswordEntryDB.id == entry_id).first()
    if not db_entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Entry not found"
        )

    try:
        if entry_update.title is not None:
            db_entry.title = entry_update.title

        if entry_update.tags is not None:
            db_entry.tags = entry_update.tags

        if entry_update.data is not None:
            encrypted_data = crypto_vault(temp_master_password, entry_update.data)
            db_entry.encrypted_data = json.dumps(encrypted_data)

        db.commit()
        db.refresh(db_entry)

        response_data = (
            entry_update.data if entry_update.data else {"message": "Data not updated"}
        )

        return PasswordEntryResponse(
            id=db_entry.id,
            title=db_entry.title,
            data=response_data,
            tags=db_entry.tags,
            created_at=db_entry.created_at,
            updated_at=db_entry.updated_at,
        )

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error updating entry: {str(e)}",
        )


@app.delete("/entries/{entry_id}")
async def delete_entry(entry_id: int, db: Session = Depends(get_db)):
    """
    Удаление записи
    """
    entry = db.query(PasswordEntryDB).filter(PasswordEntryDB.id == entry_id).first()
    if not entry:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Entry not found"
        )

    try:
        db.delete(entry)
        db.commit()
        return {"message": "Entry deleted successfully"}

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error deleting entry: {str(e)}",
        )


@app.post("/encrypt-test", response_model=EncryptDecryptResponse)
async def encrypt_test(data: dict, request: DecryptRequest):
    """
    Тестовая функция шифрования
    """
    try:
        encrypted = crypto_vault(request.master_password, data)
        return EncryptDecryptResponse(
            success=True, data=encrypted, message="Data encrypted successfully"
        )
    except Exception as e:
        return EncryptDecryptResponse(
            success=False, error=str(e), message="Encryption failed"
        )


@app.post("/decrypt-test", response_model=EncryptDecryptResponse)
async def decrypt_test(encrypted_data: dict, request: DecryptRequest):
    """
    Тестовая функция дешифрования
    """
    try:
        decrypted = crypto_vault(
            request.master_password, encrypted_package=encrypted_data
        )
        return EncryptDecryptResponse(
            success=True, data=decrypted, message="Data decrypted successfully"
        )
    except ValueError as e:
        return EncryptDecryptResponse(
            success=False, error=str(e), message="Decryption failed"
        )


@app.get("/")
async def root():
    """Корневой endpoint"""
    return {
        "message": "Crypto Password Manager API",
        "version": "1.0.0",
        "endpoints": {
            "setup": "/setup/master-password",
            "create_entry": "/entries/",
            "list_entries": "/entries/",
            "decrypt_entry": "/entries/{id}/decrypt",
            "encrypt_test": "/encrypt-test",
            "decrypt_test": "/decrypt-test",
        },
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8005)

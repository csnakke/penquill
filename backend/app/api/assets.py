import os
import uuid

import aiofiles
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.config import settings
from app.deps import get_db, get_current_user
from app.models.asset import Asset
from app.models.user import User
from app.schemas.asset import AssetOut
from app.utils.files import safe_filename, ensure_dir

router = APIRouter()


@router.post("/upload", response_model=AssetOut, status_code=status.HTTP_201_CREATED)
async def upload_asset(
    file: UploadFile = File(...),
    finding_id: uuid.UUID = Query(None),
    project_id: uuid.UUID = Query(None),
    caption: str = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> AssetOut:
    """Upload an asset file (image, screenshot, etc.)."""
    ensure_dir(settings.assets_dir)
    original_name = safe_filename(file.filename or "upload")
    asset_id = uuid.uuid4()
    ext = os.path.splitext(original_name)[1]
    stored_name = f"{asset_id}{ext}"
    dest_path = os.path.join(settings.assets_dir, stored_name)

    content = await file.read()
    size_bytes = len(content)

    async with aiofiles.open(dest_path, "wb") as f:
        await f.write(content)

    asset = Asset(
        id=asset_id,
        filename=original_name,
        path=dest_path,
        mime_type=file.content_type,
        size_bytes=size_bytes,
        finding_id=finding_id,
        project_id=project_id,
        caption=caption,
    )
    db.add(asset)
    db.commit()
    db.refresh(asset)
    return AssetOut.model_validate(asset)


@router.get("/{asset_id}")
def get_asset(
    asset_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> FileResponse:
    """Download an asset by ID."""
    asset = db.query(Asset).filter(Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    if not os.path.exists(asset.path):
        raise HTTPException(status_code=404, detail="Asset file not found on disk")
    return FileResponse(
        asset.path,
        media_type=asset.mime_type or "application/octet-stream",
        filename=asset.filename,
    )


@router.delete("/{asset_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_asset(
    asset_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> None:
    asset = db.query(Asset).filter(Asset.id == asset_id).first()
    if not asset:
        raise HTTPException(status_code=404, detail="Asset not found")
    if os.path.exists(asset.path):
        os.remove(asset.path)
    db.delete(asset)
    db.commit()

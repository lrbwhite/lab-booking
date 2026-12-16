from backend.models.lab import Lab
from backend.schemas.lab import LabResponse, LabCreateRequest, LabUpdateRequest
from sqlalchemy.orm import Session
from backend.common.response import PageResponse
from backend.common.exceptions import BusinessException



def get_lab_page_list(db: Session, page: int, page_size: int,keywords:str|None=None,status:int|None=None):
    """分页查询实验室"""
    query = db.query(Lab)
    if keywords:
        query = query.filter(Lab.name.like(f"%{keywords}%"))
    if status is not None:
        query=query.filter(Lab.status==status)
    total = query.count()
    item=(
        query.order_by(Lab.id.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all() 
        )
    return PageResponse(list=[LabResponse.model_validate(lab) for lab in item],total=total)
 
def get_lab(db: Session, lab_id: int):
    lab = db.query(Lab).filter(Lab.id == lab_id).first()
    if not lab:
        raise BusinessException(code=404, msg="实验室不存在")
    return LabResponse.model_validate(lab)

def create_lab(db: Session, data: LabCreateRequest):
    """创建实验室"""
    exist_lab = db.query(Lab).filter(Lab.name == data.name).first()
    if exist_lab:
        raise BusinessException(code=400, msg="实验室已存在")
    lab_dict = data.model_dump()
    lab=Lab(**lab_dict) #{"key1:value1","key2:value2"}->key1=value1,key2=value2
    db.add(lab)
    db.commit()
    db.refresh(lab)
    return LabResponse.model_validate(lab)

def update_lab(db: Session, lab_id: int, data: LabUpdateRequest):
    """更新实验室信息"""
    lab = db.query(Lab).filter(Lab.id == lab_id).first()
    if not lab:
        raise BusinessException(code=404, msg="实验室不存在")
    payload = data.model_dump(exclude_none=True)
    for field,value in payload.items():
        setattr(lab, field, value)
    db.commit()
    db.refresh(lab)
    return LabResponse.model_validate(lab)

def delete_lab(db: Session, lab_id: int):
    """删除实验室"""
    lab = db.query(Lab).filter(Lab.id == lab_id).first()
    if not lab:
        raise BusinessException(code=404, msg="实验室不存在")
    db.delete(lab)
    db.commit()
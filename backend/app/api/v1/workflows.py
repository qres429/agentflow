from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.user import Workflow, WorkflowVersion
from app.services.nl2workflow import nl2workflow_service
from app.workflows.engine import workflow_engine

router = APIRouter(prefix="/workflows", tags=["工作流"])


# Pydantic Models
class WorkflowCreate(BaseModel):
    name: str
    description: Optional[str] = None
    graph_data: Dict[str, Any]


class WorkflowUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    graph_data: Optional[Dict[str, Any]] = None


class WorkflowResponse(BaseModel):
    id: str
    name: str
    description: Optional[str]
    graph_data: Dict[str, Any]
    is_template: bool
    is_public: bool
    owner_id: str
    created_at: str
    updated_at: str


class ExecutionCreate(BaseModel):
    workflow_id: str
    input_data: Optional[Dict[str, Any]] = {}


class ExecutionResponse(BaseModel):
    id: str
    workflow_id: str
    status: str
    input_data: Optional[Dict]
    output_data: Optional[Dict]
    error_message: Optional[str]
    started_at: str
    finished_at: Optional[str]


class NL2WorkflowRequest(BaseModel):
    prompt: str
    name: Optional[str] = "New Workflow"


@router.post("", response_model=WorkflowResponse)
def create_workflow(
    workflow: WorkflowCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    db_workflow = Workflow(
        name=workflow.name,
        description=workflow.description,
        graph_data=workflow.graph_data,
        owner_id=current_user.id
    )
    db.add(db_workflow)
    db.commit()
    db.refresh(db_workflow)
    
    return WorkflowResponse(
        id=db_workflow.id,
        name=db_workflow.name,
        description=db_workflow.description,
        graph_data=db_workflow.graph_data,
        is_template=db_workflow.is_template,
        is_public=db_workflow.is_public,
        owner_id=db_workflow.owner_id,
        created_at=db_workflow.created_at.isoformat(),
        updated_at=db_workflow.updated_at.isoformat()
    )


@router.get("", response_model=List[WorkflowResponse])
def list_workflows(
    skip: int = 0,
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    workflows = db.query(Workflow).filter(
        Workflow.owner_id == current_user.id
    ).offset(skip).limit(limit).all()
    
    return [
        WorkflowResponse(
            id=w.id,
            name=w.name,
            description=w.description,
            graph_data=w.graph_data,
            is_template=w.is_template,
            is_public=w.is_public,
            owner_id=w.owner_id,
            created_at=w.created_at.isoformat(),
            updated_at=w.updated_at.isoformat()
        )
        for w in workflows
    ]


@router.get("/templates", response_model=List[WorkflowResponse])
def list_templates(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """获取公开模板"""
    workflows = db.query(Workflow).filter(
        Workflow.is_template == True,
        Workflow.is_public == True
    ).offset(skip).limit(limit).all()
    
    return [
        WorkflowResponse(
            id=w.id,
            name=w.name,
            description=w.description,
            graph_data=w.graph_data,
            is_template=w.is_template,
            is_public=w.is_public,
            owner_id=w.owner_id,
            created_at=w.created_at.isoformat(),
            updated_at=w.updated_at.isoformat()
        )
        for w in workflows
    ]


@router.get("/{workflow_id}", response_model=WorkflowResponse)
def get_workflow(
    workflow_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    workflow = db.query(Workflow).filter(
        Workflow.id == workflow_id,
        Workflow.owner_id == current_user.id
    ).first()
    
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    return WorkflowResponse(
        id=workflow.id,
        name=workflow.name,
        description=workflow.description,
        graph_data=workflow.graph_data,
        is_template=workflow.is_template,
        is_public=workflow.is_public,
        owner_id=workflow.owner_id,
        created_at=workflow.created_at.isoformat(),
        updated_at=workflow.updated_at.isoformat()
    )


@router.put("/{workflow_id}", response_model=WorkflowResponse)
def update_workflow(
    workflow_id: str,
    workflow_update: WorkflowUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    workflow = db.query(Workflow).filter(
        Workflow.id == workflow_id,
        Workflow.owner_id == current_user.id
    ).first()
    
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    # 保存旧版本
    if workflow_update.graph_data and workflow.graph_data != workflow_update.graph_data:
        version = db.query(WorkflowVersion).filter(
            WorkflowVersion.workflow_id == workflow_id
        ).count() + 1
        
        old_version = WorkflowVersion(
            workflow_id=workflow_id,
            version=version,
            graph_data=workflow.graph_data
        )
        db.add(old_version)
    
    # 更新
    if workflow_update.name is not None:
        workflow.name = workflow_update.name
    if workflow_update.description is not None:
        workflow.description = workflow_update.description
    if workflow_update.graph_data is not None:
        workflow.graph_data = workflow_update.graph_data
    
    db.commit()
    db.refresh(workflow)
    
    return WorkflowResponse(
        id=workflow.id,
        name=workflow.name,
        description=workflow.description,
        graph_data=workflow.graph_data,
        is_template=workflow.is_template,
        is_public=workflow.is_public,
        owner_id=workflow.owner_id,
        created_at=workflow.created_at.isoformat(),
        updated_at=workflow.updated_at.isoformat()
    )


@router.delete("/{workflow_id}")
def delete_workflow(
    workflow_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    workflow = db.query(Workflow).filter(
        Workflow.id == workflow_id,
        Workflow.owner_id == current_user.id
    ).first()
    
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    db.delete(workflow)
    db.commit()
    
    return {"message": "Workflow deleted"}


@router.post("/nl2workflow")
def create_workflow_from_nl(
    request: NL2WorkflowRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """从自然语言创建工作流"""
    graph_data = nl2workflow_service.parse(request.prompt)
    
    # 保存工作流
    db_workflow = Workflow(
        name=request.name or "New Workflow",
        description=f"Created from: {request.prompt}",
        graph_data=graph_data,
        owner_id=current_user.id
    )
    db.add(db_workflow)
    db.commit()
    db.refresh(db_workflow)
    
    return {
        "workflow_id": db_workflow.id,
        "graph_data": graph_data
    }


@router.post("/execute", response_model=ExecutionResponse)
async def execute_workflow(
    execution: ExecutionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """执行工作流"""
    workflow = db.query(Workflow).filter(
        Workflow.id == execution.workflow_id,
        Workflow.owner_id == current_user.id
    ).first()
    
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    # 创建执行记录
    from app.models.user import Execution as ExecModel
    exec_record = ExecModel(
        workflow_id=execution.workflow_id,
        user_id=current_user.id,
        status="running",
        input_data=execution.input_data
    )
    db.add(exec_record)
    db.commit()
    db.refresh(exec_record)
    
    try:
        # 执行工作流
        result = await workflow_engine.execute(
            workflow.graph_data,
            execution.input_data or {},
            {"user_id": current_user.id}
        )
        
        # 更新执行状态
        exec_record.status = "success"
        exec_record.output_data = result
        exec_record.finished_at = datetime.utcnow()
        
    except Exception as e:
        exec_record.status = "failed"
        exec_record.error_message = str(e)
        exec_record.finished_at = datetime.utcnow()
    
    db.commit()
    
    return ExecutionResponse(
        id=exec_record.id,
        workflow_id=exec_record.workflow_id,
        status=exec_record.status,
        input_data=exec_record.input_data,
        output_data=exec_record.output_data,
        error_message=exec_record.error_message,
        started_at=exec_record.started_at.isoformat(),
        finished_at=exec_record.finished_at.isoformat() if exec_record.finished_at else None
    )

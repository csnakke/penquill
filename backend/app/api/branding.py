"""
Branding endpoints are mounted under /projects and defined in projects.py.
This module re-exports the router for any standalone use.
"""
from fastapi import APIRouter

router = APIRouter()

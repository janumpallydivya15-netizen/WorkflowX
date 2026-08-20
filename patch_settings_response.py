import re

with open('backend/app/routers/settings.py', 'r') as f:
    content = f.read()

resp_schema = """
class SettingsResponse(BaseModel):
    id: int
    max_retries: int
    initial_delay_seconds: int
    backoff_strategy: str
    max_backoff_delay_seconds: int
    retry_enabled: bool
    auto_recovery_enabled: bool

    class Config:
        from_attributes = True
"""
if "SettingsResponse" not in content:
    content = content.replace("class SettingsUpdate(BaseModel):", resp_schema + "\nclass SettingsUpdate(BaseModel):")
    
    content = content.replace('@router.get("")', '@router.get("", response_model=SettingsResponse)')
    content = content.replace('@router.put("")', '@router.put("", response_model=SettingsResponse)')
    content = content.replace('@router.post("/reset")', '@router.post("/reset", response_model=SettingsResponse)')

    with open('backend/app/routers/settings.py', 'w') as f:
        f.write(content)
    print("Patched settings.py with response model")
else:
    print("Already patched")

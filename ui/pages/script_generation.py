"""Script Generation page."""

from nicegui import ui
from uuid import UUID
import httpx
from db.database import SessionLocal
from models.models import Project, Script
from ui.utils import create_header, status_badge, format_date, COLORS

@ui.page('/scripts/{project_id}')
async def script_generation_page(project_id: str):
    """Script generation page with LLM integration."""
    
    try:
        project_uuid = UUID(project_id)
    except ValueError:
        ui.label("Invalid project ID").classes("text-red-500")
        return
    
    # Fetch project from database
    try:
        db = SessionLocal()
        project = db.query(Project).filter(Project.uuid == project_uuid).first()
        db.close()
        
        if not project:
            ui.label("Project not found").classes("text-red-500")
            return
    except Exception as e:
        ui.label(f"Error loading project: {str(e)}").classes("text-red-500")
        return
    
    create_header(f"Generate Script: {project.name}")
    
    with ui.column().classes("w-full h-full gap-6 p-6"):
        
        # --- Project Header ---
        with ui.card().classes("w-full dashboard-card"):
            with ui.column().classes("gap-2 p-6"):
                ui.label(f"Topic: {project.topic}").classes("text-lg font-semibold")
                ui.label(f"Style: {project.style}").classes("text-gray-600")
        
        # --- Generation Controls ---
        with ui.card().classes("w-full dashboard-card"):
            with ui.column().classes("gap-4 p-6"):
                ui.label("Generate Script").classes("text-lg font-semibold")
                
                with ui.row().classes("w-full gap-4"):
                    llm_provider = ui.select(
                        ["groq", "ollama"],
                        label="LLM Provider",
                        value="groq"
                    ).classes("flex-grow")
                    
                    # Model names based on provider
                    def update_models():
                        if llm_provider.value == "groq":
                            model_options = [
                                "mixtral-8x7b-32768",
                                "llama2-70b-4096",
                                "gemma-7b-it",
                            ]
                            model_input.set_options(model_options)
                            model_input.value = "mixtral-8x7b-32768"
                        else:  # ollama
                            model_options = [
                                "mistral",
                                "llama2",
                                "neural-chat",
                                "openchat",
                                "orca-mini",
                            ]
                            model_input.set_options(model_options)
                            model_input.value = "mistral"
                    
                    model_input = ui.select(
                        ["mixtral-8x7b-32768", "llama2-70b-4096", "gemma-7b-it"],
                        label="Model",
                        value="mixtral-8x7b-32768"
                    ).classes("flex-grow")
                    
                    llm_provider.on_change(update_models)
                
                style_input = ui.select(
                    ["Informative", "Funny", "Inspirational", "Minimalist", "Educational"],
                    label="Script Style",
                    value=project.style
                ).classes("w-full")
                
                # State variables
                state = {
                    "generating": False,
                    "script_content": "",
                    "prompt": "",
                    "raw_response": "",
                    "provider": "",
                    "model": "",
                    "execution_time": 0,
                    "token_usage": {},
                    "script_id": None,
                }
                
                async def generate_script():
                    """Generate script using LLM."""
                    state["generating"] = True
                    generate_btn.disable()
                    spinner.set_visibility(True)
                    
                    try:
                        async with httpx.AsyncClient() as client:
                            response = await client.post(
                                "http://127.0.0.1:8000/api/scripts/generate",
                                json={
                                    "project_id": str(project.uuid),
                                    "topic": project.topic,
                                    "style": style_input.value,
                                    "provider": llm_provider.value,
                                },
                                timeout=120
                            )
                        
                        if response.status_code == 200:
                            data = response.json()
                            state["script_content"] = data["script"]
                            state["prompt"] = data["prompt"]
                            state["raw_response"] = data["raw_response"]
                            state["provider"] = data["provider"]
                            state["model"] = data["model"]
                            state["execution_time"] = data["execution_time"]
                            state["token_usage"] = data.get("token_usage", {})
                            
                            # Update UI
                            update_display()
                            ui.notify("Script generated successfully!", color="positive")
                        else:
                            error_msg = response.json().get("detail", response.text) if response.headers.get("content-type") == "application/json" else response.text
                            ui.notify(f"Error: {error_msg}", color="negative")
                    
                    except Exception as e:
                        ui.notify(f"Error generating script: {str(e)}", color="negative")
                    
                    finally:
                        state["generating"] = False
                        generate_btn.enable()
                        spinner.set_visibility(False)
                
                with ui.row().classes("w-full items-center justify-between"):
                    spinner = ui.spinner("dots", size="lg", color="primary").set_visibility(False)
                    generate_btn = ui.button(
                        "Generate Script",
                        on_click=generate_script,
                        icon="auto_awesome"
                    ).props("color=primary")
        
        # --- Script Display Section (Initially Hidden) ---
        script_section = ui.card().classes("w-full dashboard-card hidden-section")
        
        with script_section:
            with ui.column().classes("gap-6 p-6"):
                
                # --- Editable Script Area ---
                with ui.column().classes("gap-2"):
                    ui.label("Generated Script").classes("text-lg font-semibold")
                    script_textarea = ui.textarea().classes("w-full min-h-64").props("outlined rows=12")
                    script_textarea.value = state["script_content"]
                
                # --- Metadata Tabs ---
                with ui.tabs().classes("w-full") as tabs:
                    metadata_tab = ui.tab("Metadata")
                    prompt_tab = ui.tab("Prompt")
                    response_tab = ui.tab("Raw Response")
                
                with ui.tab_panels(tabs, value=metadata_tab).classes("w-full"):
                    
                    # --- Metadata Tab ---
                    with ui.tab_panel(metadata_tab):
                        with ui.column().classes("gap-4 p-4 w-full"):
                            with ui.grid(columns=2).classes("w-full gap-4"):
                                
                                with ui.column():
                                    ui.label("Provider").classes("text-gray-600 text-sm font-semibold")
                                    provider_label = ui.label(state["provider"]).classes("text-lg font-mono")
                                
                                with ui.column():
                                    ui.label("Model").classes("text-gray-600 text-sm font-semibold")
                                    model_label = ui.label(state["model"]).classes("text-lg font-mono")
                                
                                with ui.column():
                                    ui.label("Execution Time").classes("text-gray-600 text-sm font-semibold")
                                    time_label = ui.label(f"{state['execution_time']:.2f}s").classes("text-lg font-mono")
                                
                                with ui.column():
                                    ui.label("Total Tokens").classes("text-gray-600 text-sm font-semibold")
                                    tokens_label = ui.label(
                                        f"{state['token_usage'].get('total_tokens', 0)}"
                                    ).classes("text-lg font-mono")
                            
                            # Token breakdown
                            with ui.row().classes("w-full gap-4"):
                                with ui.column():
                                    ui.label("Prompt Tokens").classes("text-gray-600 text-sm font-semibold")
                                    prompt_tokens = ui.label(
                                        f"{state['token_usage'].get('prompt_tokens', 0)}"
                                    ).classes("text-sm font-mono")
                                
                                with ui.column():
                                    ui.label("Completion Tokens").classes("text-gray-600 text-sm font-semibold")
                                    completion_tokens = ui.label(
                                        f"{state['token_usage'].get('completion_tokens', 0)}"
                                    ).classes("text-sm font-mono")
                    
                    # --- Prompt Tab ---
                    with ui.tab_panel(prompt_tab):
                        prompt_display = ui.textarea().classes("w-full min-h-64").props("outlined rows=12 readonly")
                        prompt_display.value = state["prompt"]
                    
                    # --- Raw Response Tab ---
                    with ui.tab_panel(response_tab):
                        response_display = ui.textarea().classes("w-full min-h-64").props("outlined rows=12 readonly")
                        response_display.value = state["raw_response"]
                
                # --- Action Buttons ---
                with ui.row().classes("w-full justify-between gap-2"):
                    
                    async def regenerate():
                        """Regenerate script."""
                        await generate_script()
                    
                    def save_script():
                        """Save script changes."""
                        try:
                            db = SessionLocal()
                            script = db.query(Script).filter(
                                Script.project_id == project.uuid
                            ).order_by(Script.created_at.desc()).first()
                            
                            if script:
                                script.content = script_textarea.value
                                db.commit()
                                ui.notify("Script saved successfully!", color="positive")
                            else:
                                ui.notify("No script found to save.", color="warning")
                            
                            db.close()
                        except Exception as e:
                            ui.notify(f"Error saving script: {str(e)}", color="negative")
                    
                    def continue_workflow():
                        """Continue to next step."""
                        try:
                            db = SessionLocal()
                            script = db.query(Script).filter(
                                Script.project_id == project.uuid
                            ).order_by(Script.created_at.desc()).first()
                            
                            if script:
                                # Update project status
                                project_obj = db.query(Project).filter(
                                    Project.uuid == project.uuid
                                ).first()
                                if project_obj:
                                    project_obj.status = "SCRIPT_READY"
                                    project_obj.current_step = "SCRIPT_READY"
                                    project_obj.completion_percentage = 10
                                    db.commit()
                                
                                ui.navigate.to(f"/keywords/{project.uuid}")
                            else:
                                ui.notify("No script found. Please generate or save first.", color="warning")
                            
                            db.close()
                        except Exception as e:
                            ui.notify(f"Error continuing workflow: {str(e)}", color="negative")
                    
                    ui.button("Regenerate", on_click=regenerate).props("flat")
                    ui.button("Save", on_click=save_script).props("color=secondary")
                    ui.button("Continue", on_click=continue_workflow).props("color=primary")
        
        # Add CSS for hidden section
        ui.add_head_html("""
        <style>
            .hidden-section { display: none; }
            .hidden-section.show { display: block; }
        </style>
        """)
        
        def update_display():
            """Update the display when script is generated."""
            # Update script content
            script_textarea.value = state["script_content"]
            
            # Update metadata labels
            provider_label.text = state["provider"]
            model_label.text = state["model"]
            time_label.text = f"{state['execution_time']:.2f}s"
            tokens_label.text = f"{state['token_usage'].get('total_tokens', 0)}"
            prompt_tokens.text = f"{state['token_usage'].get('prompt_tokens', 0)}"
            completion_tokens.text = f"{state['token_usage'].get('completion_tokens', 0)}"
            
            # Update text areas
            prompt_display.value = state["prompt"]
            response_display.value = state["raw_response"]
            
            # Show script section
            script_section.classes(remove="hidden-section")
            script_section.classes(add="show")

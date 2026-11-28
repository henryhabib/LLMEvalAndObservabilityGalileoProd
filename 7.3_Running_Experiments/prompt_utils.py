"""
Prompt Store Utilities

Helper functions for Module 7.3: Prompt Store and Templates
"""

import random
import string
from datetime import datetime


def generate_prompt_id() -> str:
    """Generate a short unique ID for prompt naming."""
    timestamp = datetime.now().strftime("%m%d_%H%M")
    suffix = ''.join(random.choices(string.ascii_lowercase, k=4))
    return f"{timestamp}_{suffix}"


# =============================================================================
# Sample Prompt Templates
# =============================================================================

def get_sample_system_prompts() -> dict:
    """
    Get sample system prompts for different use cases.
    Returns a dict of use_case -> system_prompt.
    """
    return {
        "customer_support": """You are a helpful customer support agent for {{ company }}.
Your role is to assist customers with their questions and issues.
Always be polite, professional, and helpful.
If you don't know the answer, say so and offer to escalate.""",

        "summarization": """You are a document summarization assistant.
Summarize the following text in {{ format }} format.
Keep the summary concise but include all key points.
Target length: {{ length }} sentences.""",

        "qa": """You are a knowledgeable assistant that answers questions.
Base your answers only on the provided context.
If the answer is not in the context, say "I don't have enough information."
Be concise and accurate.""",

        "router": """You are a request classifier.
Analyze the user's message and classify it into one of these categories:
{{ categories }}
Respond with ONLY the category name, nothing else.""",

        "safety_layer": """You are a content safety filter.
Review the following content and check for:
- Harmful or dangerous content
- Personal information (PII)
- Inappropriate language
- Policy violations

Respond with a JSON object:
{"safe": true/false, "concerns": ["list of concerns if any"]}"""
    }


def get_sample_user_prompts() -> dict:
    """
    Get sample user prompt templates for different use cases.
    """
    return {
        "customer_support": "{{ user_question }}",
        
        "summarization": """Please summarize the following text:

{{ text }}""",
        
        "qa": """Context:
{{ context }}

Question: {{ question }}""",
        
        "router": "{{ user_message }}",
        
        "safety_layer": """Content to review:
{{ content }}"""
    }


def get_prompt_template(use_case: str) -> list[dict]:
    """
    Get a complete prompt template (system + user) for a use case.
    
    Args:
        use_case: One of 'customer_support', 'summarization', 'qa', 'router', 'safety_layer'
    
    Returns:
        List of message dicts with role and content
    """
    system_prompts = get_sample_system_prompts()
    user_prompts = get_sample_user_prompts()
    
    if use_case not in system_prompts:
        raise ValueError(f"Unknown use case: {use_case}. Options: {list(system_prompts.keys())}")
    
    return [
        {"role": "system", "content": system_prompts[use_case]},
        {"role": "user", "content": user_prompts[use_case]}
    ]


# =============================================================================
# Prompt Variations for A/B Testing
# =============================================================================

def get_prompt_variations() -> dict:
    """
    Get prompt variations for A/B testing exercises.
    Returns variations A (minimal) and B (explicit constraints).
    """
    return {
        "prompt_a": {
            "name": "minimal_prompt",
            "description": "Minimal brand/tone constraints",
            "system": """You are a helpful assistant.
Answer the user's question.""",
            "user": "{{ question }}"
        },
        
        "prompt_b": {
            "name": "explicit_prompt", 
            "description": "Explicit voice + structure + constraints",
            "system": """You are a friendly and professional customer support agent for TechCorp.

VOICE & TONE:
- Be warm and conversational, but professional
- Use "we" when referring to the company
- Never use jargon without explaining it

STRUCTURE:
- Start with a brief acknowledgment of the question
- Provide a clear, step-by-step answer
- End with an offer to help further

CONSTRAINTS:
- Keep responses under 150 words
- Never make promises about refunds or compensation
- If unsure, suggest contacting a human agent""",
            "user": "Customer question: {{ question }}"
        }
    }


# =============================================================================
# Model Settings Presets
# =============================================================================

def get_model_settings_presets() -> dict:
    """
    Get preset model settings for different use cases.
    """
    return {
        "precise": {
            "description": "Low temperature for factual/deterministic tasks",
            "temperature": 0.1,
            "max_tokens": 500,
            "model_alias": "GPT-4o"
        },
        
        "balanced": {
            "description": "Balanced settings for general use",
            "temperature": 0.5,
            "max_tokens": 1000,
            "model_alias": "GPT-4o"
        },
        
        "creative": {
            "description": "High temperature for creative/varied outputs",
            "temperature": 0.9,
            "max_tokens": 1500,
            "model_alias": "GPT-4o"
        },
        
        "fast": {
            "description": "Smaller model for speed/cost optimization",
            "temperature": 0.3,
            "max_tokens": 256,
            "model_alias": "GPT-4o-mini"
        }
    }


# =============================================================================
# Template Rendering (for preview/debugging)
# =============================================================================

def render_template(template: str, variables: dict) -> str:
    """
    Render a mustache-style template with variables.
    This is for preview purposes - Splunk AO does this automatically.
    
    Args:
        template: String with {{ variable }} placeholders
        variables: Dict of variable_name -> value
    
    Returns:
        Rendered string with variables substituted
    """
    result = template
    for key, value in variables.items():
        result = result.replace(f"{{{{ {key} }}}}", str(value))
        result = result.replace(f"{{{{{key}}}}}", str(value))  # No spaces
    return result


def preview_prompt(template: list[dict], variables: dict) -> None:
    """
    Preview a prompt template with sample variables.
    
    Args:
        template: List of message dicts with role and content
        variables: Dict of variable_name -> value
    """
    print("=" * 60)
    print("PROMPT PREVIEW")
    print("=" * 60)
    
    for msg in template:
        role = msg.get("role", "unknown").upper()
        content = msg.get("content", "")
        rendered = render_template(content, variables)
        
        print(f"\n[{role}]")
        print("-" * 40)
        print(rendered)
    
    print("\n" + "=" * 60)


# =============================================================================
# Prompt Organization Helpers
# =============================================================================

def get_lifecycle_stages() -> dict:
    """
    Get lifecycle stage definitions for prompt organization.
    """
    return {
        "draft": {
            "description": "Work in progress, not ready for testing",
            "naming_suffix": "_draft",
            "example": "customer-support_draft"
        },
        "candidate": {
            "description": "Ready for A/B testing or evaluation",
            "naming_suffix": "_candidate",
            "example": "customer-support_candidate_v2"
        },
        "production": {
            "description": "Approved and deployed",
            "naming_suffix": "",
            "example": "customer-support"
        },
        "deprecated": {
            "description": "No longer in use, kept for reference",
            "naming_suffix": "_deprecated",
            "example": "customer-support_v1_deprecated"
        }
    }


def get_use_case_categories() -> list[str]:
    """
    Get standard use case categories for prompt organization.
    """
    return [
        "summarization",
        "qa",
        "classification",
        "extraction",
        "generation",
        "routing",
        "safety",
        "translation",
        "code",
        "other"
    ]


def suggest_prompt_name(use_case: str, stage: str, version: int = 1) -> str:
    """
    Suggest a standardized prompt name.
    
    Args:
        use_case: The prompt's use case (e.g., 'summarization')
        stage: Lifecycle stage ('draft', 'candidate', 'production', 'deprecated')
        version: Version number
    
    Returns:
        Suggested prompt name
    """
    stages = get_lifecycle_stages()
    
    if stage not in stages:
        raise ValueError(f"Unknown stage: {stage}. Options: {list(stages.keys())}")
    
    suffix = stages[stage]["naming_suffix"]
    
    if stage == "production":
        return f"{use_case}-v{version}"
    else:
        return f"{use_case}-v{version}{suffix}"


# =============================================================================
# Sample Datasets for Prompt Testing
# =============================================================================

def get_sample_prompt_test_data() -> list[dict]:
    """
    Get sample data for testing prompt templates.
    """
    return [
        {
            "input": {
                "question": "How do I reset my password?",
                "company": "TechCorp"
            }
        },
        {
            "input": {
                "question": "What's your refund policy?",
                "company": "TechCorp"
            }
        },
        {
            "input": {
                "question": "My order hasn't arrived yet",
                "company": "TechCorp"
            }
        },
        {
            "input": {
                "question": "Can I change my subscription plan?",
                "company": "TechCorp"
            }
        },
        {
            "input": {
                "question": "I'm having trouble logging in",
                "company": "TechCorp"
            }
        }
    ]


if __name__ == "__main__":
    # Demo the utilities
    print("Prompt Store Utilities Demo")
    print("=" * 60)
    
    # Show sample templates
    print("\n📝 Available Use Cases:")
    for use_case in get_sample_system_prompts().keys():
        print(f"  - {use_case}")
    
    # Preview a template
    print("\n📋 Preview 'customer_support' template:")
    template = get_prompt_template("customer_support")
    variables = {"company": "TechCorp", "user_question": "How do I reset my password?"}
    preview_prompt(template, variables)
    
    # Show A/B variations
    print("\n🔀 A/B Test Variations:")
    variations = get_prompt_variations()
    for key, var in variations.items():
        print(f"  {key}: {var['description']}")
    
    # Show model presets
    print("\n⚙️ Model Settings Presets:")
    presets = get_model_settings_presets()
    for name, settings in presets.items():
        print(f"  {name}: temp={settings['temperature']}, max_tokens={settings['max_tokens']}")

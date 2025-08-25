from __future__ import annotations
from typing import Dict, Any
from jinja2 import Template

SOAP_TEMPLATE = """# SOAP Note

**Subjective**
- Chief complaint: {{ chief_complaint or '' }}
- HPI: {{ history_of_present_illness or '' }}
- ROS: {{ review_of_systems or '' }}

**Objective**
- Exam: {{ examination or '' }}

**Assessment**
{% for a in assessment or [] -%}
- {{ a }}
{% endfor %}

**Plan**
{% for p in plan or [] -%}
- {{ p }}
{% endfor %}

**Follow-up / Tasks**
{% for t in follow_up_tasks or [] -%}
- [ ] {{ t }}
{% endfor %}

**Codes (demo)**
{% for c in icd10_codes or [] -%}
- {{ c.code }} — {{ c.desc }}
{% endfor %}

_Clinician: {{ clinician_name or '' }} | Clinic: {{ clinic or '' }}_
"""

GP_LETTER_TEMPLATE = """# Referral Letter (GP)

**Patient**: {{ patient_name or 'N/A' }}
**Referring Clinician**: {{ clinician_name or 'N/A' }} ({{ clinic or '' }})

**Reason for referral / Chief complaint**  
{{ chief_complaint or '' }}

**History of Present Illness**  
{{ history_of_present_illness or '' }}

**Examination**  
{{ examination or '' }}

**Impression / Assessment**  
{% for a in assessment or [] -%}
- {{ a }}
{% endfor %}

**Plan / Recommendations**  
{% for p in plan or [] -%}
- {{ p }}
{% endfor %}

**Follow-up**  
{% for t in follow_up_tasks or [] -%}
- {{ t }}
{% endfor %}

**Coding (demo)**  
{% for c in icd10_codes or [] -%}
- {{ c.code }} — {{ c.desc }}
{% endfor %}
"""

def render_soap_note(note: Dict[str, Any], clinician_name: str = "", clinic: str = "") -> str:
    t = Template(SOAP_TEMPLATE)
    return t.render(clinician_name=clinician_name, clinic=clinic, **note)

def render_gp_letter(note: Dict[str, Any], clinician_name: str = "", clinic: str = "", patient_name: str = "") -> str:
    t = Template(GP_LETTER_TEMPLATE)
    return t.render(clinician_name=clinician_name, clinic=clinic, patient_name=patient_name, **note)

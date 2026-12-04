"""
VANA Governed AI Agent Orchestrator & Supervisor
================================================
Implements Section 4 of the VANA + BIQOS Sprint Task Assignment:
  - Declarative Agent Registry (32 agents across 5 functional tiers).
  - Strict user-in-the-loop supervisor controls: Identifiable, dismissible, pausable, disableable.
  - Rate limiting, session isolation, and loop prevention.
  - Strict governance boundaries: Agents may guide, explain, and validate;
    they CANNOT grant permissions, alter MasterDB schemas, or trigger physical dispatches.
  - Ground-truth reporting: Separates operational, integrating, and planned agents.
"""

import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

BACKEND_DIR = Path(__file__).resolve().parent
REGISTRY_PATH = BACKEND_DIR / "agent_registry.json"


class AgentSupervisor:
    """
    Supervises, rate-limits, and isolates the 30+ agent ecosystem.
    Enforces that AI agents never bypass governance or trigger autonomous execution.
    """

    def __init__(self, registry_file: Path = REGISTRY_PATH):
        self.registry_file = registry_file
        self.paused_agents: set[str] = set()
        self.invocation_counts: dict[str, int] = {}
        self.session_rate_limits: dict[str, list[float]] = {}
        self.max_requests_per_minute = 30
        self._load_registry()

    def _load_registry(self) -> None:
        if self.registry_file.is_file():
            with open(self.registry_file, "r", encoding="utf-8") as f:
                self.registry_data = json.load(f)
        else:
            self.registry_data = {
                "ecosystem": "VANA Forest Intelligence",
                "version": "2.0.0",
                "total_registered_agents": 0,
                "summary": {"operational": 0, "integrating": 0, "planned": 0, "total": 0},
                "tiers": [],
                "agents": [],
            }
        self.agents_map = {a["agent_id"]: a for a in self.registry_data.get("agents", [])}

    def get_registry(self) -> Dict[str, Any]:
        """Returns the full declarative registry with live supervisor states."""
        reg = dict(self.registry_data)
        # Augment agents with live supervisor state
        augmented_agents = []
        for a in reg.get("agents", []):
            agent_copy = dict(a)
            agent_copy["is_active"] = a["agent_id"] not in self.paused_agents
            agent_copy["total_invocations"] = self.invocation_counts.get(a["agent_id"], 0)
            augmented_agents.append(agent_copy)
        reg["agents"] = augmented_agents
        return reg

    def get_agent(self, agent_id: str) -> Optional[Dict[str, Any]]:
        a = self.agents_map.get(agent_id)
        if not a:
            return None
        res = dict(a)
        res["is_active"] = agent_id not in self.paused_agents
        res["total_invocations"] = self.invocation_counts.get(agent_id, 0)
        return res

    def list_agents(
        self, category: Optional[str] = None, status: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        agents = []
        for a in self.registry_data.get("agents", []):
            if category and a.get("category") != category:
                continue
            if status and a.get("status") != status.upper():
                continue
            item = dict(a)
            item["is_active"] = a["agent_id"] not in self.paused_agents
            item["total_invocations"] = self.invocation_counts.get(a["agent_id"], 0)
            agents.append(item)
        return agents

    def toggle_agent(self, agent_id: str, enabled: bool) -> Dict[str, Any]:
        """User supervisory control: allows pausing or resuming an agent."""
        if agent_id not in self.agents_map:
            return {"status": "ERROR", "message": f"Agent '{agent_id}' not found."}

        if enabled:
            self.paused_agents.discard(agent_id)
            state = "ACTIVE"
        else:
            self.paused_agents.add(agent_id)
            state = "PAUSED"

        return {
            "status": "UPDATED",
            "agent_id": agent_id,
            "supervisor_state": state,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

    def _check_rate_limit(self, session_key: str) -> bool:
        """Rate limiting & loop prevention: max 30 requests per minute per session."""
        now = time.time()
        timestamps = self.session_rate_limits.get(session_key, [])
        # Keep timestamps from the last 60 seconds
        recent = [t for t in timestamps if now - t < 60.0]
        if len(recent) >= self.max_requests_per_minute:
            return False
        recent.append(now)
        self.session_rate_limits[session_key] = recent
        return True

    @staticmethod
    def _normalize_lang(lang: Optional[str]) -> str:
        if not isinstance(lang, str):
            return "en"
        raw = lang.strip().lower()
        if not raw:
            return "en"
        for part in raw.split(","):
            primary = part.split(";")[0].strip().replace("_", "-").split("-")[0]
            if primary in ("en", "hi", "mr"):
                return primary
        return "en"

    def interact(
        self,
        agent_id: str,
        user_prompt: str,
        context: Optional[Dict[str, Any]] = None,
        user_role: str = "FIELD_AGENT",
        session_id: str = "default_session",
        lang: str = "en",
    ) -> Dict[str, Any]:
        """
        Executes a controlled, governed agent interaction.
        Strictly enforces:
          - Rejection if paused by user.
          - Rate limits & loop prevention.
          - Zero autonomous dispatch permissions.
        """
        resolved_lang = self._normalize_lang(lang)
        agent = self.get_agent(agent_id)
        if not agent:
            not_found_msgs = {
                "en": f"Agent '{agent_id}' is not registered in the ecosystem.",
                "hi": f"एजेंट '{agent_id}' तंत्र में पंजीकृत नहीं है।",
                "mr": f"एजंट '{agent_id}' प्रणालीमध्ये नोंदणीकृत नाही.",
            }
            return {
                "status": "NOT_FOUND",
                "language": resolved_lang,
                "message": not_found_msgs[resolved_lang],
                "governance_allowed": False,
            }

        # 1. User Supervisory Pause Check
        if not agent.get("is_active"):
            paused_msgs = {
                "en": f"Agent '{agent['name']}' ({agent_id}) is currently paused by user. Enable it in the AI Agent Center to resume assistance.",
                "hi": f"एजेंट '{agent['name']}' ({agent_id}) उपयोगकर्ता द्वारा रोका गया है। सहायता फिर से शुरू करने के लिए इसे AI एजेंट केंद्र में सक्रिय करें।",
                "mr": f"एजंट '{agent['name']}' ({agent_id}) वापरकर्त्याद्वारे तात्पुरते थांबवले आहे. मदत पुन्हा सुरू करण्यासाठी AI एजंट केंद्रात सक्रिय करा.",
            }
            return {
                "status": "PAUSED_BY_USER",
                "agent_id": agent_id,
                "language": resolved_lang,
                "message": paused_msgs[resolved_lang],
                "governance_allowed": False,
            }

        # 2. Rate Limiting & Loop Prevention
        if not self._check_rate_limit(session_id):
            rate_msgs = {
                "en": "Interaction rate limit exceeded (maximum 30 requests per minute). Throttling to prevent agent loops.",
                "hi": "संपर्क दर सीमा पार हो गई (प्रति मिनट अधिकतम 30 अनुरोध)। एजेंट लूप रोकने के लिए सीमा लागू।",
                "mr": "संपर्क दर मर्यादा ओलांडली (प्रति मिनिट कमाल 30 विनंत्या). एजंट लूप टाळण्यासाठी मर्यादा लागू.",
            }
            return {
                "status": "RATE_LIMITED",
                "agent_id": agent_id,
                "language": resolved_lang,
                "message": rate_msgs[resolved_lang],
                "governance_allowed": False,
            }

        # Track invocation
        self.invocation_counts[agent_id] = self.invocation_counts.get(agent_id, 0) + 1
        now_iso = datetime.now(timezone.utc).isoformat()
        clean_prompt = (user_prompt or "").strip().lower()

        # 3. Grounded Deterministic Responses for Operational Agents
        if agent["status"] == "OPERATIONAL":
            recover_msgs = {
                "en": "Offline queue active. Stored observations will auto-sync when network connectivity returns.",
                "hi": "ऑफ़लाइन कतार सक्रिय है। नेटवर्क कनेक्टिविटी लौटते ही सहेजे गए अवलोकन स्वतः सिंक हो जाएंगे।",
                "mr": "ऑफलाइन रांग सक्रिय आहे. नेटवर्क जोडणी परत आल्यावर जतन केलेली निरीक्षणे आपोआप सिंक होतील.",
            }
            failclosed_msgs = {
                "en": "Fail-closed watchdog active: uncalibrated hardware or missing context strictly evaluates to ABSTAIN (noop).",
                "hi": "फेल-क्लोज़्ड वॉचडॉग सक्रिय: असत्यापित हार्डवेयर या अधूरा संदर्भ होने पर नियम सख्ती से ABSTAIN (noop) लागू करता है।",
                "mr": "फेल-क्लोज्ड वॉचडॉग सक्रिय: अप्रमाणित हार्डवेअर किंवा अपुरा संदर्भ असल्यास नियम काटेकोरपणे ABSTAIN (noop) लागू करतो.",
            }
            default_op_msgs = {
                "en": f"Agent {agent['name']} ({agent_id}) operational. Analyzing task telemetry with read-only permissions.",
                "hi": f"एजेंट {agent['name']} ({agent_id}) सक्रिय है। केवल-पठन अनुमतियों के साथ कार्य टेलीमेट्री का विश्लेषण किया जा रहा है।",
                "mr": f"एजंट {agent['name']} ({agent_id}) कार्यरत आहे. केवळ-वाचन परवानग्यांसह कार्य टेलीमेट्रीचे विश्लेषण सुरू आहे.",
            }

            if agent_id == "AGT-UI-GUIDE-01":
                response_text = self._handle_general_guide(clean_prompt, user_role, resolved_lang)
            elif agent_id == "AGT-UI-ONBOARD-02":
                response_text = self._handle_onboarding_guide(user_role, resolved_lang)
            elif agent_id == "AGT-UI-FORM-03":
                response_text = self._handle_form_guide(clean_prompt, context, resolved_lang)
            elif agent_id == "AGT-UI-RECOVER-04":
                response_text = recover_msgs[resolved_lang]
            elif agent_id == "AGT-GOV-SANSKAR-01":
                response_text = self._handle_sanskar_explainer(context, resolved_lang)
            elif agent_id == "AGT-GOV-FAILCLOSED-02":
                response_text = failclosed_msgs[resolved_lang]
            else:
                response_text = default_op_msgs[resolved_lang]

            return {
                "status": "SUCCESS",
                "agent_id": agent_id,
                "agent_name": agent["name"],
                "category": agent["category"],
                "language": resolved_lang,
                "response": response_text,
                "governance_bounds": {
                    "can_execute_physical_actions": False,
                    "can_modify_schema": False,
                    "can_grant_permissions": False,
                    "user_controllable": True,
                },
                "timestamp": now_iso,
            }

        # 4. Roadmap Disclosures for Integrating & Planned Agents
        planned_msgs = {
            "en": (
                f"Agent '{agent['name']}' ({agent_id}) is in the {agent['status']} lifecycle phase. "
                f"Purpose: {agent['purpose']}. Planned runtime: {agent.get('runtime', 'Worker container')}."
            ),
            "hi": (
                f"एजेंट '{agent['name']}' ({agent_id}) वर्तमान में {agent['status']} चरण में है। "
                f"उद्देश्य: {agent['purpose']}। नियोजित रनटाइम: {agent.get('runtime', 'Worker container')}।"
            ),
            "mr": (
                f"एजंट '{agent['name']}' ({agent_id}) सध्या {agent['status']} टप्प्यात आहे. "
                f"उद्देश: {agent['purpose']}. नियोजित रनटाइम: {agent.get('runtime', 'Worker container')}."
            ),
        }
        return {
            "status": "PLANNED_AGENT",
            "agent_id": agent_id,
            "agent_name": agent["name"],
            "category": agent["category"],
            "lifecycle_state": agent["status"],
            "language": resolved_lang,
            "response": planned_msgs[resolved_lang],
            "governance_bounds": {
                "can_execute_physical_actions": False,
                "can_modify_schema": False,
                "can_grant_permissions": False,
                "user_controllable": True,
            },
            "timestamp": now_iso,
        }

    def _handle_general_guide(self, prompt: str, role: str, lang: str = "en") -> str:
        if "role" in prompt or "who" in prompt:
            return {
                "en": f"You are logged in as {role}. Platform Admins govern dispatches, Forest Officers review telemetry, and Field Agents submit observations.",
                "hi": f"आप {role} के रूप में लॉग इन हैं। प्लेटफ़ॉर्म एडमिन प्रेषण का संचालन करते हैं, वन अधिकारी टेलीमेट्री की समीक्षा करते हैं, और फील्ड एजेंट अवलोकन दर्ज करते हैं।",
                "mr": f"तुम्ही {role} म्हणून लॉग इन केले आहे. प्लॅटफॉर्म अ‍ॅडमिन पाठवण्यावर नियंत्रण ठेवतात, वन अधिकारी टेलीमेट्री तपासतात आणि फील्ड एजंट निरीक्षणे नोंदवतात.",
            }[lang]
        if "calibration" in prompt or "sensor" in prompt:
            return {
                "en": "Sensor calibration requires signed SHA-256 certificates registered in MasterDB. Uncalibrated hardware strictly triggers ABSTAIN (noop).",
                "hi": "सेंसर अंशांकन के लिए MasterDB में पंजीकृत हस्ताक्षरित SHA-256 प्रमाणपत्र आवश्यक है। अप्रमाणित हार्डवेयर सख्ती से ABSTAIN (noop) लागू करता है।",
                "mr": "सेन्सर कॅलिब्रेशनसाठी MasterDB मध्ये नोंदणीकृत स्वाक्षरी केलेले SHA-256 प्रमाणपत्र आवश्यक आहे. अप्रमाणित हार्डवेअर काटेकोरपणे ABSTAIN (noop) लागू करते.",
            }[lang]
        if "pravah" in prompt or "context" in prompt:
            return {
                "en": "Pravah (Group 2) supplies catchment and environmental context. If unreachable, VANA uses deterministic local stand-in or safely fails closed.",
                "hi": "प्रवाह (समूह 2) जलग्रहण और पर्यावरणीय संदर्भ प्रदान करता है। अनुपलब्ध होने पर, VANA सुरक्षित फेल-क्लोज़्ड नियम अपनाता है।",
                "mr": "प्रवाह (गट 2) पाणलोट आणि पर्यावरणीय संदर्भ पुरवतो. उपलब्ध नसल्यास, VANA सुरक्षित फेल-क्लोज्ड नियम वापरतो.",
            }[lang]
        return {
            "en": "VANA Guidance Assistant: Available to explain forest zones (Thane Creek, Maval, Samachar), observation intake, and SANSKAR governance.",
            "hi": "VANA मार्गदर्शन सहायक: वन क्षेत्रों (ठाणे क्रीक, मावल, समाचार), अवलोकन प्रविष्टि और SANSKAR शासन नियमों को समझाने के लिए उपलब्ध।",
            "mr": "VANA मार्गदर्शन सहाय्यक: वन क्षेत्रे (ठाणे खाडी, मावळ, समाचार), निरीक्षण नोंदणी आणि SANSKAR शासन नियम समजावून सांगण्यासाठी उपलब्ध.",
        }[lang]

    def _handle_onboarding_guide(self, role: str, lang: str = "en") -> str:
        if role == "ADMIN":
            return {
                "en": "Welcome, Administrator. Your primary dashboard displays live surveillance zones, MasterDB records, ecosystem health, and SANSKAR governance controls.",
                "hi": "स्वागत है, प्रशासक। आपका मुख्य डैशबोर्ड लाइव निगरानी क्षेत्र, MasterDB रिकॉर्ड, पारिस्थितिकी स्थिति और SANSKAR नियंत्रण दिखाता है।",
                "mr": "स्वागत आहे, प्रशासक. तुमचा मुख्य डॅशबोर्ड थेट देखरेख क्षेत्रे, MasterDB नोंदी, परिसंस्थेची स्थिती आणि SANSKAR नियंत्रण दर्शवतो.",
            }[lang]
        elif role == "FOREST_OFFICER":
            return {
                "en": "Welcome, Forest Officer. Use the Observation Review Queue to inspect incoming field telemetry, verify calibration certificates, and review evidence.",
                "hi": "स्वागत है, वन अधिकारी। आने वाली फील्ड टेलीमेट्री, अंशांकन प्रमाणपत्र और साक्ष्यों की जांच के लिए अवलोकन समीक्षा कतार का उपयोग करें।",
                "mr": "स्वागत आहे, वन अधिकारी. येणारी फील्ड टेलीमेट्री, कॅलिब्रेशन प्रमाणपत्रे आणि पुरावे तपासण्यासाठी निरीक्षण पडताळणी रांग वापरा.",
            }[lang]
        return {
            "en": "Welcome, Field Agent. Use the New Observation intake form to submit field data. If working in remote areas, data is saved offline and synced when connected.",
            "hi": "स्वागत है, फील्ड एजेंट। क्षेत्रीय डेटा भेजने के लिए नया अवलोकन प्रविष्टि फ़ॉर्म उपयोग करें। दूरस्थ क्षेत्रों में डेटा ऑफ़लाइन सहेजा जाता है और नेटवर्क आने पर सिंक होता है।",
            "mr": "स्वागत आहे, फील्ड एजंट. क्षेत्रीय माहिती पाठवण्यासाठी नवीन निरीक्षण नोंदणी फॉर्म वापरा. दुर्गम भागात माहिती ऑफलाइन जतन होते आणि नेटवर्क आल्यावर सिंक होते.",
        }[lang]

    def _handle_form_guide(self, prompt: str, context: Optional[Dict[str, Any]], lang: str = "en") -> str:
        return {
            "en": "Observation Form Guide: Ensure coordinates fall within Maharashtra forest divisions. Natural key format: {SURVEY}-{ZONE}-{FLIGHT}-{SENSOR}-OBS{SEQ}.",
            "hi": "अवलोकन फ़ॉर्म मार्गदर्शिका: सुनिश्चित करें कि निर्देशांक महाराष्ट्र वन प्रभागों के भीतर हों। प्राकृतिक कुंजी प्रारूप: {SURVEY}-{ZONE}-{FLIGHT}-{SENSOR}-OBS{SEQ}।",
            "mr": "निरीक्षण फॉर्म मार्गदर्शक: निर्देशांक महाराष्ट्र वन विभागांच्या हद्दीत असल्याची खात्री करा. नैसर्गिक की स्वरूप: {SURVEY}-{ZONE}-{FLIGHT}-{SENSOR}-OBS{SEQ}.",
        }[lang]

    def _handle_sanskar_explainer(self, context: Optional[Dict[str, Any]], lang: str = "en") -> str:
        ctx = context or {}
        ruling = ctx.get("ruling", "ABSTAIN")
        reason = ctx.get("decision_reason", "Authoritative evidence threshold not met.")
        if ruling == "ABSTAIN":
            return {
                "en": f"SANSKAR Rationale: The evaluation resulted in ABSTAIN (noop) because: {reason}. Statutory rules prohibit automated dispatch without complete proof.",
                "hi": f"SANSKAR व्याख्या: मूल्यांकन का परिणाम ABSTAIN (noop) रहा क्योंकि: {reason}। वैधानिक नियम पूर्ण प्रमाण के बिना स्वचालित प्रेषण की अनुमति नहीं देते।",
                "mr": f"SANSKAR स्पष्टीकरण: मूल्यमापनाचा निकाल ABSTAIN (noop) आला कारण: {reason}. वैधानिक नियमांनुसार पूर्ण पुराव्याशिवाय स्वयंचलित कार्यवाही प्रतिबंधित आहे.",
            }[lang]
        return {
            "en": "SANSKAR Rationale: Evaluated as ALLOW because authoritative context and verified sensor calibration were confirmed by an authorized Administrator.",
            "hi": "SANSKAR व्याख्या: परिणाम ALLOW रहा क्योंकि अधिकृत प्रशासक द्वारा प्रामाणिक संदर्भ और सत्यापित सेंसर अंशांकन की पुष्टि की गई।",
            "mr": "SANSKAR स्पष्टीकरण: अधिकृत प्रशासकाने प्रामाणिक संदर्भ आणि प्रमाणित सेन्सर कॅलिब्रेशनची पुष्टी केल्यामुळे ALLOW निर्णय देण्यात आला.",
        }[lang]

    def get_metrics(self) -> Dict[str, Any]:
        """Returns live ecosystem operational metrics and supervisor telemetry."""
        reg_summary = self.registry_data.get("summary", {})
        return {
            "status": "HEALTHY",
            "total_agents": self.registry_data.get("total_registered_agents", 0),
            "breakdown": {
                "operational_count": reg_summary.get("operational", 0),
                "integrating_count": reg_summary.get("integrating", 0),
                "planned_count": reg_summary.get("planned", 0),
            },
            "supervisor": {
                "paused_agents_count": len(self.paused_agents),
                "paused_agents": sorted(list(self.paused_agents)),
                "active_agents_count": len(self.agents_map) - len(self.paused_agents),
                "total_invocations": sum(self.invocation_counts.values()),
                "rate_limits_enforced": True,
                "max_requests_per_minute": self.max_requests_per_minute,
            },
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }


# Global Singleton Orchestrator Instance
orchestrator = AgentSupervisor()

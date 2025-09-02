import frappe
import requests
import json
import re
from frappe import _

API_KEY = frappe.conf.get("api_key")



def speech_to_text(file_bytes: bytes, filename: str):
    supported_formats = ['.m4a', '.webm', '.mp4', '.wav', '.mp3', '.ogg']
    if not any(filename.lower().endswith(fmt) for fmt in supported_formats):
        frappe.throw(_("File must be in supported audio format (.m4a, .webm, .mp4, .wav, .mp3, .ogg)"))
    if not file_bytes:
        frappe.throw(_("Empty file uploaded"))

    frappe.logger().info(f"Processing audio file: {filename}, size: {len(file_bytes)} bytes")

    try:
        if filename.lower().endswith('.webm'):
            mime_type = "audio/webm"
        elif filename.lower().endswith('.m4a'):
            mime_type = "audio/m4a"
        elif filename.lower().endswith('.mp4'):
            mime_type = "audio/mp4"
        elif filename.lower().endswith('.wav'):
            mime_type = "audio/wav"
        elif filename.lower().endswith('.mp3'):
            mime_type = "audio/mp3"
        elif filename.lower().endswith('.ogg'):
            mime_type = "audio/ogg"
        else:
            mime_type = "audio/webm"  

        files = {"file": (filename, file_bytes, mime_type)}
        
        frappe.logger().info(f"Sending to Groq API with MIME type: {mime_type}")
        
        response = requests.post(
            "https://api.groq.com/openai/v1/audio/transcriptions",
            headers={"Authorization": f"Bearer {API_KEY}"},
            files=files,
            data={"model": "whisper-large-v3"},
            timeout=30 
        )

        frappe.logger().info(f"Groq API response status: {response.status_code}")
        
        response.raise_for_status()
        response_json = response.json()
        
        if "text" not in response_json:
            frappe.logger().error(f"Invalid transcription response: {response_json}")
            frappe.throw(_("Invalid transcription response from API"))
            
        text = response_json["text"].strip()
        frappe.logger().info(f"Raw transcription: {text}")
        return text

    except requests.Timeout:
        frappe.throw(_("Transcription API timeout. Please try again."))
    except requests.RequestException as e:
        frappe.logger().error(f"Transcription API error: {str(e)}")
        frappe.throw(_("Transcription API failed: {0}").format(str(e)))



def validate_sentence(raw_text: str):
    url = "https://api.groq.com/openai/v1/chat/completions"
    prompt = f"""
You are a pharmacy assistant with expertise in pharmaceutical names.
The input contains tablet names, possibly with quantities (e.g., "1", "two") or punctuation (e.g., commas, periods).
Correct spelling to standard or plausible pharmaceutical names.
Ignore quantities, units, and punctuation.
Output ONLY a space-separated string of corrected tablet names, nothing else.
Common corrections:
- "paracetamol" → "Paracetamol"
- "colpal" → "Colpal"
- "citricin" → "Cetirizine"
- "sardidon" → "Saridon"
- "crosin" → "Crocin"
- "dolo 650" → "Dolo-650"
- "aspirin" → "Aspirin"
- If a name is close to a known tablet name, correct it; otherwise, retain it as is.
Output example: "Paracetamol Colpal Cetirizine Saridon"
Input: "{raw_text}"
    """
    try:
        payload = {
            "model": "llama-3.3-70b-versatile",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.0
        }
        response = requests.post(
            url,
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json"
            },
            data=json.dumps(payload),
            timeout=30
        )
        response.raise_for_status()
        res_json = response.json()
        if "choices" not in res_json or not res_json["choices"]:
            frappe.throw(_("Invalid validation response from API"))
        validated = res_json["choices"][0]["message"]["content"].strip()
        frappe.logger().info(f"Validated sentence: {validated}")
        return validated
    except requests.RequestException as e:
        frappe.logger().error(f"Validation API error: {str(e)}")
        frappe.throw(_("Validation API failed: {0}").format(str(e)))


def extract_items(validated_sentence: str):
    url = "https://api.groq.com/openai/v1/chat/completions"
    prompt = f"""
You are a pharmacy billing assistant.
The input is a space-separated string of tablet names (e.g., "Paracetamol Colpal Cetirizine Saridon").
Extract each tablet name as an item in a JSON array.
⚠️ RULES:
- Output ONLY valid JSON (array of objects).
- Each object must have "Item" (tablet name) and "Quantity" (always "").
- Split the input by spaces; treat each word or hyphenated word (e.g., "Dolo-650") as a tablet name.
- Ignore empty strings, quantities, or invalid entries.
- Do NOT interpret any word as a quantity or unit.
- Output ONLY the JSON array, no additional text or explanations.

Input: "{validated_sentence}"

Example output: [{{"Item": "Paracetamol", "Quantity": ""}}, {{"Item": "Colpal", "Quantity": ""}}]
    """
    try:
        payload = {
            "model": "llama-3.3-70b-versatile",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.0,
            "response_format": {"type": "json_object"}
        }
        response = requests.post(
            url,
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json"
            },
            data=json.dumps(payload),
            timeout=30
        )
        response.raise_for_status()
        res_json = response.json()

        if "choices" not in res_json or not res_json["choices"]:
            frappe.throw(_("Invalid extraction response from API"))

        extracted = res_json["choices"][0]["message"]["content"].strip()
        frappe.logger().info(f"Raw extracted response: {extracted}")

        # Remove code fences
        cleaned_response = re.sub(r'^```json\s*|\s*```$', '', extracted).strip()

        parsed_data = json.loads(cleaned_response)
        if isinstance(parsed_data, dict):
            for key in parsed_data:
                if isinstance(parsed_data[key], list):
                    items = parsed_data[key]
                    break
            else:
                items = [{"Item": name, "Quantity": ""} for name in validated_sentence.split() if name.strip()]
        else:
            items = parsed_data

        frappe.logger().info(f"Extracted items: {items}")
        return items
    except json.JSONDecodeError as e:
        frappe.logger().warning(f"JSON parsing failed, creating items manually: {str(e)}")
        return [{"Item": name, "Quantity": ""} for name in validated_sentence.split() if name.strip()]
    except requests.RequestException as e:
        frappe.logger().error(f"Extraction API error: {str(e)}")
        frappe.throw(_("Extraction API failed: {0}").format(str(e)))



def generate_final_json(raw_text, validated_sentence, items):
    return {
        "pharmacy_billing": {
            "raw_transcription": raw_text,
            "validated_sentence": validated_sentence,
            "items": items,
            "status": "success" if items else "failure",
            "item_count": len(items)
        }
    }


@frappe.whitelist(allow_guest=True)
def process_audio(file_data, filename, docname=None):
    """
    file_data: base64 encoded string of audio 
    filename: actual filename
    docname: document name (optional)
    """
    import base64

    try:
        frappe.logger().info(f"Starting audio processing for file: {filename}")
        
        file_bytes = base64.b64decode(file_data)
        frappe.logger().info(f"Decoded {len(file_bytes)} bytes of audio data")
        
        raw_text = speech_to_text(file_bytes, filename)
        validated_sentence = validate_sentence(raw_text)
        items = extract_items(validated_sentence)
        final_json = generate_final_json(raw_text, validated_sentence, items)

        frappe.logger().info(f"Processing complete. Found {len(items)} items.")
        return final_json

    except Exception as e:
        error_msg = str(e)
        frappe.logger().error(f"Audio processing failed: {error_msg}")
        frappe.log_error(f"Audio processing failed: {error_msg}")
        return {
            "pharmacy_billing": {
                "status": "error",
                "error_message": error_msg,
                "raw_transcription": "",
                "validated_sentence": "",
                "items": []
            }
        }
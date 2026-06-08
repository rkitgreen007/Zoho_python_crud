import requests
import json

class ZohoCRUDManager:
    def __init__(self, client_id, client_secret, refresh_token, module_api_name, data_domain="https://www.zohoapis.com"):
        """
        :param module_api_name: The API Name of your Zoho Module (e.g., "Contacts", "Leads", or "User_Data")
        """
        self.client_id = client_id
        self.client_secret = client_secret
        self.refresh_token = refresh_token
        self.module = module_api_name
        self.data_domain = data_domain.rstrip('/')
        self.access_token = None

    def refresh_token_if_needed(self):
        """Fetches a fresh, short-lived OAuth2 access token valid for 1 hour."""
        url = "https://accounts.zoho.com/oauth/v2/token"
        payload = {
            "grant_type": "refresh_token",
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "refresh_token": self.refresh_token
        }
        response = requests.post(url, data=payload)
        if response.status_code == 200:
            self.access_token = response.json().get("access_token")
            return self.access_token
        else:
            raise Exception(f"OAuth Authentication Failed: {response.text}")

    def _get_headers(self):
        if not self.access_token:
            self.refresh_token_if_needed()
        return {
            "Authorization": f"Zoho-oauthtoken {self.access_token}",
            "Content-Type": "application/json"
        }

    # ==========================================
    # 1. CREATE (POST)
    # ==========================================
    def create_record(self, name, email, phone):
        """Creates a new row/record in the specified module."""
        url = f"{self.data_domain}/crm/v7/{self.module}"
        
        # Zoho maps default primary fields to Last_Name or Name depending on the module.
        # Make sure your payload keys match the exact "API Names" in your Zoho setup.
        payload = {
            "data": [
                {
                    "Last_Name": name,  # Standard modules often use Last_Name as the primary identifier
                    "Email": email,
                    "Phone": phone
                }
            ]
        }
        
        response = requests.post(url, headers=self._get_headers(), json=payload)
        return response.status_code, response.json()

    # ==========================================
    # 2. READ (GET)
    # ==========================================
    def read_record(self, record_id):
        """Retrieves a specific record by its unique Zoho Record ID."""
        url = f"{self.data_domain}/crm/v7/{self.module}/{record_id}"
        response = requests.get(url, headers=self._get_headers())
        return response.status_code, response.json()

    # ==========================================
    # 3. UPDATE (PUT)
    # ==========================================
    def update_record(self, record_id, updated_fields):
        """
        Updates specific fields of an existing record.
        :param updated_fields: dict containing fields to change (e.g. {"Phone": "99999999"})
        """
        url = f"{self.data_domain}/crm/v7/{self.module}"
        
        # Build payload. The target record ID must be inside the dictionary block.
        payload = {
            "data": [
                {
                    "id": record_id,
                    **updated_fields
                }
            ]
        }
        
        response = requests.put(url, headers=self._get_headers(), json=payload)
        return response.status_code, response.json()

    # ==========================================
    # 4. DELETE (DELETE)
    # ==========================================
    def delete_record(self, record_id):
        """Deletes a specific record using its ID."""
        url = f"{self.data_domain}/crm/v7/{self.module}/{record_id}"
        response = requests.delete(url, headers=self._get_headers())
        return response.status_code, response.json()


# ==========================================
#               EXECUTION FLOW
# ==========================================
if __name__ == "__main__":
    # App Credentials (Replace with yours)
    CLIENT_ID = "1000.XXXXXXXXXXXXXXXXXXXXXXXXXXXXXX"
    CLIENT_SECRET = "abcdef1234567890abcdef1234567890"
    REFRESH_TOKEN = "1000.yyyyyyyyyyyyyyyyyyyyyyyyyyyyyy"
    
    # We will target the native "Contacts" module for this demo. 
    # If you built a custom table named User Data, replace this with your custom Module API name.
    MODULE_NAME = "Contacts" 

    # Initialize Manager
    zoho_db = ZohoCRUDManager(CLIENT_ID, CLIENT_SECRET, REFRESH_TOKEN, MODULE_NAME)

    print("--- 1. Testing CREATE Operation ---")
    c_status, c_res = zoho_db.create_record(name="John Doe", email="johndoe@example.com", phone="1234567890")
    print(f"Status: {c_status}\nResponse: {json.dumps(c_res, indent=2)}\n")

    # Extract the system-generated ID assigned to our new entry to perform RUD actions
    try:
        record_id = c_res["data"][0]["details"]["id"]
    except (KeyError, IndexError):
        print("Failed to acquire record ID. Verify credentials/scopes and try again.")
        exit()

    print(f"--- 2. Testing READ Operation for ID: {record_id} ---")
    r_status, r_res = zoho_db.read_record(record_id)
    print(f"Status: {r_status}\nResponse: {json.dumps(r_res, indent=2)}\n")

    print(f"--- 3. Testing UPDATE Operation (Changing phone number) ---")
    u_status, u_res = zoho_db.update_record(record_id, {"Phone": "9876543210"})
    print(f"Status: {u_status}\nResponse: {json.dumps(u_res, indent=2)}\n")

    print(f"--- 4. Testing DELETE Operation ---")
    d_status, d_res = zoho_db.delete_record(record_id)
    print(f"Status: {d_status}\nResponse: {json.dumps(d_res, indent=2)}\n")

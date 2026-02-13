from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from datetime import datetime,timezone  
import urllib.parse
import uuid
from config import Config
from db import insert_test, get_test_by_clinic
from logger import log_message


class MyRequestHandler(BaseHTTPRequestHandler):

    def send_json(self, status_code, payload):
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(payload).encode())

    def do_GET(self):
        request_id = str(uuid.uuid4())
        parsed_url = urllib.parse.urlparse(self.path)
        endpoint_str = f"GET {parsed_url.path}"

        log_message({
            "event": "request_received",
            "endpoint": endpoint_str,
            "method": "GET",
            "request_id": request_id
        })

        # Health check
        if parsed_url.path == "/health":
            log_message({
                "event": "health_check",
                "endpoint": endpoint_str,
                "method": "GET",
                "status": 200,
                "request_id": request_id
            })
            self.send_json(200, {
                "status": "success",
                "message": "Server is running",
                "timestamp": datetime.now(timezone.utc).isoformat()
            })
            return

        # GET /tests?clinic_id=xxx

        elif parsed_url.path == "/tests":
            query_params = urllib.parse.parse_qs(parsed_url.query)
            clinic_id = query_params.get("clinic_id")
            if not clinic_id:
                 log_message({
                    "event": "validation_failure",
                    "endpoint": endpoint_str,
                    "status": 400,
                    "reason": "Missing clinic_id query parameter",
                    "request_id": request_id
                })
                 self.send_json(400, {"error": "Missing clinic_id query parameter"})
                 return

            clinic_id = clinic_id[0]

            status, result = get_test_by_clinic(clinic_id)

            if status == "success": 
                log_message({
                    "event": "request_success",
                    "endpoint": endpoint_str,
                    "status": 200,
                    "clinic_id": clinic_id,
                    "result_count": len(result),
                    "request_id": request_id
                })
                self.send_json(200, {"tests": result})
            else:
                log_message({
                    "event": "db_failure",
                    "endpoint": endpoint_str,
                    "status": 500,
                    "reason": result,
                    "request_id": request_id
                })
                self.send_json(500, {"error": "Internal server error"})
                return
        else:
                log_message({
                "event": "not_found",
                "endpoint": endpoint_str,
                "method": "GET",
                "status": 404,
                "request_id": request_id
                })
                self.send_json(404, {
                    "status": "error",
                    "message": "Endpoint not found"
                })

    #  POST /tests 

    def do_POST(self):
        request_id =str(uuid.uuid4())
        endpoint_str = f"POST {self.path}" 

        log_message({
            "event": "request_received",
            "endpoint": endpoint_str,
            "method": "POST",
            "request_id": request_id
        })
        
        if self.path != "/tests":
            log_message({
                "event": "not_found",
                "endpoint": endpoint_str,
                "method": "POST",
                "status": 404,
                "request_id": request_id
            })
            self.send_json(404, {"error": "Not Found"})
            return
        
        try:
            content_length =int(self.headers.get('Content-Length', 0))
            body =self.rfile.read(content_length) 

            try:
                data =json.loads(body) 
            except json.JSONDecodeError: 
                log_message({
                    "event": "validation_failure",
                    "endpoint": endpoint_str,
                    "status": 400,
                    "reason": "Invalid JSON",
                    "request_id": request_id
                })
                self.send_json(400,{"error": "Invalid JSON"}) 
                return 
            required_fields =[
                "test_id",
                "patient_id",
                "clinic_id",
                "test_type",
                "result",
            ]

            for field in required_fields: 
                if field not in data:
                    log_message({
                        "event": "validation_failure",
                        "endpoint": endpoint_str,
                        "status": 400,
                        "reason": f"Missing required field: {field}",
                        "request_id": request_id
                    })
                    self.send_json(400,{"error": f"Missing required field: {field}"}) 
                    return
                if not isinstance(data[field],str) or not data[field].strip(): 
                    log_message({
                        "event": "validation_failure",
                        "endpoint": endpoint_str,
                        "status": 400,
                        "reason": f"Invalid value for field: {field}",
                        "request_id": request_id
                    })
                    self.send_json(400,{"error": f"Invalid value for field: {field}"}) 
                    return       
            data["test_id"] = data["test_id"].upper()
            data["patient_id"] = data["patient_id"].upper()
            data["clinic_id"] = data["clinic_id"].upper()
            # insert data into database 
            status,message =insert_test(data)

            if status == "success": 
                log_message({
                    "event": "request_success",
                    "endpoint": endpoint_str,
                    "status": 201,
                    "test_id": data["test_id"],
                    "request_id": request_id
                })
                self.send_json(201, {"message": "Test created successfully"})
            elif status == "duplicate":
                log_message({
                    "event": "duplicate_conflict",
                    "endpoint": endpoint_str,
                    "status": 409,
                    "test_id": data["test_id"],
                    "request_id": request_id
                })
                self.send_json(409, {"error": "Duplicate test_id"})
            else:
                log_message({
                    "event": "db_failure",
                    "endpoint": endpoint_str,
                    "status": 500,
                    "reason": message,
                    "request_id": request_id
                })
                self.send_json(500, {"error": "Internal server error"})

        except Exception as e:
                log_message({
                "event": "unexpected_failure",
                "endpoint": endpoint_str,  
                "status": 500,
                "reason": str(e),
                "request_id": request_id
            })
                self.send_json(500,{"error": "Internal Server Error"})

if __name__ == "__main__":
    config = Config()

    server = HTTPServer((config.HOST, config.PORT), MyRequestHandler)
    print(f"Server running on http://{config.HOST}:{config.PORT}")
    server.serve_forever()

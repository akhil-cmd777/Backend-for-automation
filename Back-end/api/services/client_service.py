import sys
import os
import uuid
from datetime import datetime
from typing import Dict, List, Optional
from boto3.dynamodb.conditions import Attr

# Add shared to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))
from shared.database import db
from shared.logging import setup_logging

logger = setup_logging()

class ClientService:
    def create_client(self, client_data: Dict) -> Dict:
        client_id = client_data.get('id') or str(uuid.uuid4())
        item = {
            'id': client_id,
            'item_type': 'client',
            'name': client_data.get('name'),
            'email': client_data.get('email'),
            'whatsapp_number': client_data.get('whatsapp_number'),
            'email_addresses': client_data.get('email_addresses', []),
            'whatsapp_numbers': client_data.get('whatsapp_numbers', []),
            'created_at': datetime.utcnow().isoformat(),
        }
        db.put_item(item)
        logger.info(f"Created notification client {client_id}")
        return item

    def list_clients(self) -> List[Dict]:
        filter_expression = Attr('item_type').eq('client')
        return db.scan_items(filter_expression)

    def get_client(self, client_id: str) -> Optional[Dict]:
        return db.get_item({'id': client_id})

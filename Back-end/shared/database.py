import boto3
from boto3.dynamodb.conditions import Attr, Key
from typing import Any, Dict, List, Optional
from .config import config
from .logging import setup_logging

logger = setup_logging()

class Database:
    def __init__(self):
        self.dynamodb = boto3.resource('dynamodb', region_name=config.AWS_REGION)
        self.table = self.dynamodb.Table(config.DYNAMODB_TABLE)

    def put_item(self, item: Dict):
        try:
            self.table.put_item(Item=item)
            logger.info(f"Item inserted: {item.get('id')}")
        except Exception as e:
            logger.error(f"Error inserting item: {e}")
            raise

    def get_item(self, key: Dict) -> Optional[Dict]:
        try:
            response = self.table.get_item(Key=key)
            return response.get('Item')
        except Exception as e:
            logger.error(f"Error getting item: {e}")
            raise

    def query_items(self, key_condition: Key) -> List[Dict]:
        try:
            response = self.table.query(KeyConditionExpression=key_condition)
            return response.get('Items', [])
        except Exception as e:
            logger.error(f"Error querying items: {e}")
            raise

    def scan_items(self, filter_expression: Any = None) -> List[Dict]:
        try:
            scan_args = {}
            if filter_expression is not None:
                scan_args['FilterExpression'] = filter_expression

            response = self.table.scan(**scan_args)
            items = response.get('Items', [])

            while response.get('LastEvaluatedKey'):
                response = self.table.scan(ExclusiveStartKey=response['LastEvaluatedKey'], **scan_args)
                items.extend(response.get('Items', []))

            return items
        except Exception as e:
            logger.error(f"Error scanning items: {e}")
            raise

db = Database()
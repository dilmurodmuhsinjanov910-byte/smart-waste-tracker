import json
from channels.generic.websocket import AsyncWebsocketConsumer

class MapConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.group_name = 'map_updates'
        
        # Join group
        await self.channel_layer.group_add(
            self.group_name,
            self.channel_name
        )
        
        await self.accept()

    async def disconnect(self, close_code):
        # Leave group
        await self.channel_layer.group_discard(
            self.group_name,
            self.channel_name
        )

    # Receive message from WebSocket
    async def receive(self, text_data):
        try:
            data = json.loads(text_data)
            # Route and broadcast messages received from clients (like simulation controls)
            await self.channel_layer.group_send(
                self.group_name,
                {
                    'type': 'map_message',
                    'message': data
                }
            )
        except Exception as e:
            print(f"Error in receive: {e}")

    # Receive message from group and send to client
    async def map_message(self, event):
        message = event['message']
        await self.send(text_data=json.dumps(message))

import json
from channels.generic.websocket import AsyncWebsocketConsumer
from .models import Message, Conversation
from django.contrib.auth.models import User
from django.utils import timezone
from .models import UserStatus

class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_name = self.scope['url_route']['kwargs']['room_name']
        self.room_group_name = f'chat_{self.room_name}'
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data):
        data = json.loads(text_data)
        message = data['message']
        sender = data['sender']

        await self.channel_layer.group_send(
            self.room_group_name,
            {'type': 'chat_message', 'message': message, 'sender': sender}
        )

    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            'message': event['message'],
            'sender': event['sender']
        }))
class CallConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_name = self.scope['url_route']['kwargs']['room_name']
        await self.channel_layer.group_add(self.room_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.room_name, self.channel_name)

    async def receive(self, text_data):
        data = json.loads(text_data)
        await self.channel_layer.group_send(
            self.room_name,
            {'type': 'signal', 'data': data}
        )

    async def signal(self, event):
        await self.send(text_data=json.dumps(event['data']))
class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_name = self.scope['url_route']['kwargs']['room_name']
        self.room_group_name = f'chat_{self.room_name}'
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data):
        data = json.loads(text_data)
        await self.channel_layer.group_send(
            self.room_group_name,
            {'type': 'chat_message', 'data': data}
        )

    async def chat_message(self, event):
        await self.send(text_data=json.dumps(event['data']))

class StatusConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        user = self.scope["user"]
        if user.is_authenticated:
            await self.channel_layer.group_add("online_users", self.channel_name)
            await self.accept()

            # Update user status → Online
            status, created = UserStatus.objects.get_or_create(user=user)
            status.is_online = True
            status.last_seen = timezone.now()
            status.save()

            await self.channel_layer.group_send(
                "online_users",
                {"type": "status_update", "username": user.username, "status": "online"}
            )

    async def disconnect(self, close_code):
        user = self.scope["user"]
        if user.is_authenticated:
            status = UserStatus.objects.get(user=user)
            status.is_online = False
            status.last_seen = timezone.now()
            status.save()

            await self.channel_layer.group_send(
                "online_users",
                {"type": "status_update", "username": user.username, "status": "offline"}
            )
            await self.channel_layer.group_discard("online_users", self.channel_name)

    async def receive(self, text_data):
        data = json.loads(text_data)
        if data.get("typing"):
            await self.channel_layer.group_send(
                "online_users",
                {"type": "typing_update", "username": data["username"]}
            )

    async def status_update(self, event):
        await self.send(text_data=json.dumps(event))

    async def typing_update(self, event):
        await self.send(text_data=json.dumps({
            "username": event["username"],
            "typing": True
        }))
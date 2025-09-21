import asyncio
from fastapi import WebSocket
from fastapi.websockets import WebSocketDisconnect


class ConnectionManager:
    """WebSocket connection manager for real-time updates"""
    
    def __init__(self):
        self.active = set()
    
    async def connect(self, websocket: WebSocket):
        """Accept a new WebSocket connection"""
        await websocket.accept()
        self.active.add(websocket)
    
    def disconnect(self, websocket: WebSocket):
        """Remove a WebSocket connection"""
        self.active.remove(websocket)
    
    async def broadcast(self, message: dict):
        """Broadcast a message to all active connections"""
        living = list(self.active)
        for connection in living:
            try:
                await connection.send_json(message)
            except:
                self.disconnect(connection)
    
    def get_active_connections_count(self):
        """Get the number of active connections"""
        return len(self.active)
    
    async def send_to_connection(self, websocket: WebSocket, message: dict):
        """Send a message to a specific connection"""
        try:
            await websocket.send_json(message)
            return True
        except:
            self.disconnect(websocket)
            return False
    
    async def broadcast_to_subset(self, connections: list, message: dict):
        """Broadcast a message to a specific subset of connections"""
        for connection in connections:
            if connection in self.active:
                try:
                    await connection.send_json(message)
                except:
                    self.disconnect(connection)
    
    def get_connection_info(self):
        """Get information about active connections"""
        return {
            'active_connections': len(self.active),
            'connection_ids': [id(conn) for conn in self.active]
        }



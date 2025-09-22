import asyncio
from fastapi import WebSocket
from fastapi.websockets import WebSocketDisconnect


class ConnectionManager:
    """WebSocket connection manager for real-time updates"""
    
    def __init__(self):
        self.active = set()
    
    async def connect(self, websocket: WebSocket):
        """Accept a new WebSocket connection"""
        try:
            await websocket.accept()
            self.active.add(websocket)
            print(f"WebSocket connected. Total connections: {len(self.active)}")
        except Exception as e:
            print(f"Error accepting WebSocket connection: {e}")
            raise
    
    def disconnect(self, websocket: WebSocket):
        """Remove a WebSocket connection"""
        try:
            self.active.discard(websocket)  # Use discard instead of remove to avoid KeyError
            print(f"WebSocket disconnected. Total connections: {len(self.active)}")
        except Exception as e:
            print(f"Error disconnecting WebSocket: {e}")
    
    async def broadcast(self, message: dict):
        """Broadcast a message to all active connections"""
        if not self.active:
            return
            
        living = list(self.active)
        disconnected = []
        
        for connection in living:
            try:
                # Check if connection is still open
                if hasattr(connection, 'client_state') and connection.client_state.name == "DISCONNECTED":
                    disconnected.append(connection)
                    continue
                    
                await connection.send_json(message)
            except Exception as e:
                print(f"Error sending to WebSocket: {e}")
                disconnected.append(connection)
        
        # Remove disconnected connections
        for connection in disconnected:
            self.disconnect(connection)
    
    async def close_all_connections(self):
        """Close all active connections gracefully"""
        if not self.active:
            return
            
        connections = list(self.active)
        for connection in connections:
            try:
                await connection.close()
            except Exception as e:
                print(f"Error closing WebSocket connection: {e}")
        
        self.active.clear()
        print(f"Closed {len(connections)} WebSocket connections")
    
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



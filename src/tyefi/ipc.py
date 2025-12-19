from types import NoneType

from tyefi.__init__ import *
import zmq
import time


class TyefiIpc:
    SERVICE_PORT = 5555  # Default port for IPC service
    UI_PORT = 5556  # Default port for UI service
    
    @staticmethod
    def get_client_port(client: TyefiEventClient) -> int:
        """Get the port for a specific TyefiEventClient."""
        if client == TyefiEventClient.SERVICE:
            return TyefiIpc.SERVICE_PORT
        elif client == TyefiEventClient.UI:
            return TyefiIpc.UI_PORT
        else:
            raise ValueError(f"Unknown TyefiEventClient: {client}")
    
    def __init__(self, client_id: TyefiEventClient, event_mgr: TyefiEventManager = None, log_level: LogSeverities = LogSeverities.WARN):
        self.__client_id = client_id
        self.__listen_port = 0
        self.__event_mgr = event_mgr if event_mgr is not None else TyefiEventManager(self.__client_id)
        self.__context = zmq.Context()
        self.__pub_socket = None
        self.__sub_sockets: dict[TyefiEventClient, zmq.Socket] = {}
        self.__sub_threads: dict[TyefiEventClient, threading.Thread] = {}
        self.__sub_listening: dict[TyefiEventClient, bool] = {}
        self.__recv_socket = None
        self.__recv_thread = None
        self.__client_sockets: dict[TyefiEventClient, zmq.Socket] = {}
        # self.__is_initialized = False
        self.__log = LogWriter(self, f"TyefiIpc[{self.__client_id.name}]", min_sev=log_level)
        self.__is_listening = False
        self.__on_message_received = Event("on_message_received")
        self.__on_message_sent = Event("on_message_sent")
        self.__unacked_messages = []

    @property
    def listen_port(self) -> int:
        """Get the port the IPC server is bound to."""
        return self.__listen_port

    @property
    def is_listening(self) -> bool:
        """Check if the IPC server is currently listening for messages."""
        return self.__is_listening
    
    @property
    def is_publishing(self):
        return self.__pub_socket is not None
    
    @property
    def is_initialized(self) -> bool:
        """Check if the IPC server has been initialized."""
        return self.__context is not None
    
    @property
    def on_message_received(self) -> Event:
        """Event that is triggered when a message is received."""
        return self.__on_message_received
    
    @property
    def on_message_sent(self) -> Event:
        """Event that is triggered when a message is sent."""
        return self.__on_message_sent
    
    @property
    def log(self) -> LogWriter:
        return self.__log
    

    
    # def initialize(self):
    #     if self.__is_initialized:
    #         self.log.error("IPC server is already initialized.")
    #         return False
    #     elif self.__context is not None or self.__recv_socket is not None:
    #         self.log.error("IPC server is not initialized, but socket and/or context are not None...")
    #         return False

    #     try:
    #         self.__is_initialized = True
    #         self.log.info(f"Initializing IPC server on port {self.listen_port}...")
    #         self.__context = zmq.Context()
    #         self.__recv_socket = self.__context.socket(zmq.REP)
    #         self.__recv_socket.bind(f"tcp://*:{self.listen_port}")
    #         return True
    #     except Exception as ex:
    #         self.log.error(f"Failed to initialize IPC server: {ex}", ex)
    #         self.__is_initialized = False
    #         return False
            
    def publish(self, message: TyefiEventArgs):
        """publish a message to all subscribers through the IPC server."""
        # if not self.is_initialized:
        #     self.log.error("IPC server is not initialized, cannot send message.")
        #     return False
        
        try:
            self.log.info(f"publishing IPC message: {message}")
            
            if self.__pub_socket is None:
                self.log.error("IPC server is not publishing, cannot send message. call start_publishing() first.")
                return False
            
            self.__pub_socket.send_string(self.__client_id.name, zmq.SNDMORE)  # Indicate that more parts will follow
            self.__pub_socket.send_pyobj(message)
            self.log.info(f"message {message.id} sent")
                
            self.__unacked_messages.append(message)
            self.__on_message_sent.emit(message=message)
            return True
        except zmq.ZMQError as ex:
            self.log.error(f"Failed to send IPC message: {ex}", ex)
            return False
        
    
    def is_subscribed(self, sub_client: TyefiEventClient) -> bool:
        return sub_client in self.__sub_listening and self.__sub_listening[sub_client] == True
    
    def __shutdown_subscriber(self, sub_client: TyefiEventClient):
        """Shutdown the subscriber for a specific client."""
        if sub_client in self.__sub_sockets:
            try:
                self.log.info(f"Shutting down subscriber for client {sub_client}...")
                sock = self.__sub_sockets[sub_client]
                
                if sub_client in self.__sub_sockets:
                    del self.__sub_sockets[sub_client]
                if sub_client in self.__sub_listening:
                    del self.__sub_listening[sub_client]

                if sock is not None:
                    self.log.info("closing subscriber socket...")
                    sock.close()
                    self.log.info("subscriber socket closed.")
                else:
                    self.log.warn(f"No socket found for client {sub_client}, nothing to shut down.")
                    
                if sub_client in self.__sub_threads:
                    self.log.info(f"waiting for subscriber thread for client {sub_client}...")
                    try:
                        self.__sub_threads[sub_client].join(timeout=5)
                        del self.__sub_threads[sub_client]
                        self.log.info(f"Subscriber thread for client {sub_client} shut down successfully.")
                    except Exception as ex:
                        self.log.error(f"Failed to join subscriber thread for client {sub_client}: {ex}", ex)
                        
                self.log.info(f"Subscriber for client {sub_client} finished shutting down.")
            except Exception as ex:
                self.log.error(f"Failed to shut down subscriber for client {sub_client}: {ex}", ex)
        else:
            self.log.warn(f"No subscriber found for client {sub_client}, nothing to shut down.")
        
    def __listen_for_sub_messages(self, sub_client: TyefiEventClient):
        try:
            sub_sock: zmq.Socket = None
            if sub_client in self.__sub_sockets:
                sub_sock = self.__sub_sockets[sub_client]
                
            if sub_sock is None:
                self.log.error(f"No subscription socket found for client {sub_client}, cannot listen for messages.")
                return
            listen_port = TyefiIpc.get_client_port(sub_client)
            self.log.info(f"IPC listening for Smessages from {sub_client} on port {listen_port}...")

            while self.is_subscribed(sub_client):
                try:
                    topic = sub_sock.recv_string()
                    self.log.info(f"IPC received topic: {topic}")
                    message = sub_sock.recv_pyobj()
                    
                    if not isinstance(message, TyefiEventArgs):
                        self.log.error(f"Received invalid message type: {type(message)}")
                        continue
                    
                    if message is None:
                        self.log.error("Received None message.")
                    elif message.event_type == TyefiEvents.ACK:
                        self.log.info(f"Received ACK for message: {message.id}")
                        try:
                            self.__unacked_messages.remove(message)
                        except ValueError:
                            self.log.warn(f"ACK received for message {message.id} that was not found in unacked messages.")
                    else:
                        self.log.info(f"Received IPC message: {message}")
                        self.__on_message_received.emit(message=message)
                        if self.__event_mgr is not None:
                            self.__event_mgr.handle_event(message)
                except zmq.ZMQError as ex:
                    self.log.error(f"ZMQ error occurred: {ex}")
        except Exception as ex:
            self.log.error(f"An error occurred while listening for IPC messages: {ex}", ex)
        finally:
            self.__shutdown_subscriber(sub_client)
            self.log.info("IPC listener thread has been shut down.")
            if sub_client in self.__sub_threads:
                del self.__sub_threads[sub_client]

    def subscribe(self, sub_client: TyefiEventClient):
        if sub_client in self.__sub_listening and self.__sub_listening[sub_client] == True:
            self.log.warn(f"Already subscribed to IPC messages from client: {sub_client}")
            return
        
        self.log.info(f"subscribing to IPC messages from client: {sub_client}")

        sub_sock = None
        if not sub_client in self.__sub_sockets:
            client_port = TyefiIpc.get_client_port(sub_client)
            self.log.info(f"Creating new socket for sub target {sub_client} on port {client_port}")
            sub_sock = self.__context.socket(zmq.SUB)
            sub_sock.setsockopt_string(zmq.SUBSCRIBE, sub_client.name)
            self.__sub_sockets[sub_client] = sub_sock
            sub_sock.connect(f"tcp://localhost:{client_port}")
        else:
            sub_sock = self.__sub_sockets[sub_client]

        if sub_sock is None:
            self.log.error(f"No socket found for target {sub_client}, cannot subscribe.")
            return False
        else:
            sub_thread = threading.Thread(target=self.__listen_for_sub_messages, daemon=False, kwargs={"sub_client": sub_client})
            self.__sub_listening[sub_client] = True
            self.__sub_threads[sub_client] = sub_thread
            sub_thread.start()
            
    def unsubscribe(self, sub_client: TyefiEventClient):
        """Unsubscribe from receiving messages from a specific client."""
        if sub_client not in self.__sub_listening or not self.__sub_listening[sub_client]:
            self.log.warn(f"Not subscribed to IPC messages from client: {sub_client}")
            return
        
        self.log.info(f"Unsubscribing from IPC messages from client: {sub_client}")
        
        try:
            self.__sub_listening[sub_client] = False
            
            start = time.time()
            
            while sub_client in self.__sub_sockets or sub_client in self.__sub_threads:
                if time.time() - start > 5:
                    self.log.error("IPC server did not stop in a timely manner, forcing shutdown.")
                    self.__shutdown_subscriber(sub_client)
                    break
                time.sleep(0.1)
            
            if sub_client in self.__sub_sockets:
                self.__sub_sockets[sub_client].close()
                del self.__sub_sockets[sub_client]
            if sub_client in self.__sub_threads:
                self.__sub_listening[sub_client] = False
                del self.__sub_threads[sub_client]
            self.log.info(f"Unsubscribed successfully from client: {sub_client}")
        except Exception as ex:
            self.log.error(f"Failed to unsubscribe from client {sub_client}: {ex}", ex)

    def unsubscribe_all(self):
        for sub_client in list(self.__sub_sockets.keys()):
            self.unsubscribe(sub_client)

    def send(self, message: TyefiEventArgs):
        """Send a message through the IPC server."""
        # if not self.is_initialized:
        #     self.log.error("IPC server is not initialized, cannot send message.")
        #     return False
        
        try:
            self.log.info(f"Sending IPC message: {message}")
            
            client_sock = NoneType
            if not message.target_client in self.__client_sockets:
                client_port = TyefiIpc.get_client_port(message.target_client)
                self.log.info(f"Creating new socket for target {message.target_client} on port {client_port}")
                client_sock = self.__context.socket(zmq.PUB)
                self.__client_sockets[message.target_client] = client_sock
                client_sock.connect(f"tcp://localhost:{client_port}")
            else:
                client_sock = self.__client_sockets[message.target_client]
                
            if client_sock is None:
                self.log.error(f"No socket found for target {message.target_client}, cannot send message.")
                return False
            self.__unacked_messages.append(message)
            client_sock.send_pyobj(message)
            self.__on_message_sent.emit(message=message)
            return True
        except zmq.ZMQError as ex:
            self.log.error(f"Failed to send IPC message: {ex}", ex)
            return False
        
    def disconnect_client(self, client: TyefiEventClient):
        """Disconnect a specific client from the IPC server."""
        if client in self.__client_sockets:
            try:
                self.log.info(f"Disconnecting client {client} from IPC server.")
                if client in self.__client_sockets:
                    self.__client_sockets[client].close()
                    del self.__client_sockets[client]
                    self.log.info(f"Client {client} disconnected successfully.")
                else:
                    self.log.warn(f"Client {client} is not connected, nothing to disconnect.")
            except Exception as ex:
                self.log.error(f"Failed to disconnect client {client}: {ex}", ex)
        else:
            self.log.warn(f"Client {client} is not connected, nothing to disconnect.")
            
    def disconnect_all_clients(self):
        """Disconnect all clients from the IPC server."""
        if not self.__client_sockets or len(self.__client_sockets) == 0:
            self.log.info("No clients connected to IPC server, nothing to disconnect.")
            return
        
        self.log.info("Disconnecting all clients from IPC server...")
        for client in list(self.__client_sockets.keys()):
            self.disconnect_client(client)
        self.log.info("All clients disconnected successfully.")
        
    def __shutdown_listener(self):
        """Shutdown the IPC server gracefully."""
        try:
            if self.__recv_socket is not None:
                self.log.info("Shutting down IPC socket...")
                self.__recv_socket.close()
                self.log.info("IPC socket shut down successfully.")
            else:
                self.log.warn("IPC socket was not initialized, nothing to shut down.")
        except Exception as ex:
            self.log.error(f"An error occurred while shutting down IPC server: {ex}", ex)
        finally:
            self.__is_listening = False
            self.__recv_socket = None
            self.__listen_port = 0
            
    def __listen_for_messages(self):
        try:
            while self.is_listening:
                try:
                    message = self.__recv_socket.recv_pyobj()
                    if message is None:
                        self.log.error("Received None message.")
                    elif message.event_type == TyefiEvents.ACK:
                        self.log.info(f"Received ACK for message: {message.get('id')}")
                        try:
                            self.__unacked_messages.remove(message)
                        except ValueError:
                            self.log.warn(f"ACK received for message {message.get('id')} that was not found in unacked messages.")
                    else:
                        self.log.info(f"Received IPC message: {message}")
                        try:
                            self.__recv_socket.send_pyobj(TyefiEventArgs.ack(message))
                        except zmq.ZMQError as ex:
                            self.log.error(f"Failed to send ACK for message {message.get('id')}: {ex}", ex)
                        self.__on_message_received.emit(message=message)
                        if self.__event_mgr is not None:
                            self.__event_mgr.handle_event(message)
                except zmq.ZMQError as ex:
                    self.log.error(f"ZMQ error occurred: {ex}")
        except Exception as ex:
            self.log.error(f"An error occurred while listening for IPC messages: {ex}", ex)
        finally:
            self.__shutdown_listener()
            self.log.info("IPC listener thread has been shut down.")
            self.__recv_thread = None
            
    def start_publishing(self):
        """Start the IPC server to publish messages on a specific port."""
        try:
            pub_port = TyefiIpc.get_client_port(self.__client_id)
            self.log.info(f"Starting IPC server to publish on port {pub_port}...")
            if self.__pub_socket is not None:
                self.log.error("IPC server is already publishing.")
                return
            
            self.__pub_socket = self.__context.socket(zmq.PUB)
            self.__pub_socket.bind(f"tcp://*:{pub_port}")
            self.log.info(f"IPC server started publishing on port {pub_port}.")
        except Exception as ex:
            self.log.error(f"Failed to start IPC publishing: {ex}", ex)
    
    def stop_publishing(self):
        """Stop the IPC server from publishing messages."""
        if self.__pub_socket is not None:
            try:
                self.log.info("Stopping IPC server publishing...")
                self.__pub_socket.close()
                self.__pub_socket = None
                self.log.info("IPC server stopped publishing successfully.")
            except Exception as ex:
                self.log.error(f"Failed to stop IPC server publishing: {ex}", ex)
        else:
            self.log.warn("IPC server is not currently publishing, nothing to stop.")

    def start_listening(self, port: int = None):
        try:
            if self.is_listening:
                self.log.error("IPC server is already listening.")
                return
            
            if port is None:
                port = TyefiIpc.get_client_port(self.__client_id)
                
            self.__is_listening = True
            if self.__recv_socket is not None:
                self.log.error(f"IPC server is not listening but recv_socket is not None, shutting down existing listener...")
                self.__shutdown_listener()
            self.__listen_port = port
            self.__recv_socket = self.__context.socket(zmq.SUB)
            self.__recv_socket.bind(f"tcp://*:{self.__listen_port}")
            
            self.__recv_thread = threading.Thread(target=self.__listen_for_messages, daemon=False)
            self.__recv_thread.start()
            
            self.log.info("IPC server is now listening for messages...")
            
            # while self.is_listening:
            #     try:
            #         message = self.__recv_socket.recv_pyobj()
            #         if message is None:
            #             self.log.error("Received None message.")
            #         elif message.event_type == TyefiEvents.ACK:
            #             self.log.info(f"Received ACK for message: {message.get('id')}")
            #             try:
            #                 self.__unacked_messages.remove(message)
            #             except ValueError:
            #                 self.log.warn(f"ACK received for message {message.get('id')} that was not found in unacked messages.")
            #         else:
            #             self.log.info(f"Received IPC message: {message}")
            #             try:
            #                 self.__recv_socket.send_pyobj(TyefiEventArgs.ack(message))
            #             except zmq.ZMQError as ex:
            #                 self.log.error(f"Failed to send ACK for message {message.get('id')}: {ex}", ex)
            #             self.__on_message_received.emit(message=message)
            #             if self.__event_mgr is not None:
            #                 self.__event_mgr.handle_event(message)
            #     except zmq.ZMQError as ex:
            #         self.log.error(f"ZMQ error occurred: {ex}")
        except Exception as ex:
            self.log.error(f"An error occurred in IPC start_listening: {ex}")
        finally:
            self.__shutdown_listener()
            
    def stop_listening(self):
        """Stop the IPC server if it is currently listening."""
        if self.is_listening:
            self.__is_listening = False
            start = time.time()
            
            while self.__recv_socket is not None or self.__context is not None:
                if time.time() - start > 5:
                    self.log.error("IPC server did not stop in a timely manner, forcing shutdown.")
                    self.__shutdown_listener()
                    break
                time.sleep(0.1)

            self.log.info("IPC server stopped successfully.")
            return True
        else:
            self.log.warn("IPC server is not currently listening, nothing to stop.")
            return False

    def shutdown(self):
        """Shutdown the IPC server and all client connections."""
        self.log.info("Shutting down IPC server...")
        
        try:
            if self.is_publishing:
                self.stop_publishing()
        except Exception as ex:
            self.log.error(f"Failed to stop IPC server publishing: {ex}", ex)
        
        try:
            self.disconnect_all_clients()
        except Exception as ex:
            self.log.error(f"Failed to disconnect all clients: {ex}", ex)
        
        try:
            self.unsubscribe_all()
        except Exception as ex:
            self.log.error(f"Failed to unsubscribe all clients: {ex}", ex)
        
        try:
            if self.is_listening:
                self.stop_listening()
            else:
                self.__shutdown_listener()
        except Exception as ex:
            self.log.error(f"Failed to stop IPC server: {ex}", ex)
            
        try:
            if self.__context is not None:
                self.log.info("terminating IPC context...")
                if len(self.__sub_threads) > 0:
                    for sub_client in list(self.__sub_threads.keys()):
                        try:
                            self.log.warn(f"attempting to unsubscribe client {sub_client} which should already be shut down...")
                            self.unsubscribe(sub_client)
                        except Exception as sub_ex:
                            self.log.error(f"Failed to unsubscribe client {sub_client} during shutdown: {sub_ex}", sub_ex)
                if len(self.__sub_threads) > 0:
                    self.log.warn("Some subscriber threads are still running, calling __context.term() and waiting for them to finish...")
                    self.__context.term()
                else:
                    self.log.info("No subscriber threads running, calling __context.destroy()...")
                    self.__context.destroy()
                self.__context = None
                self.log.info("IPC server shut down successfully.")
            else:
                self.log.warn("IPC server was not running, nothing to shut down.")
        except Exception as ex:
            self.log.error(f"Failed to shut down IPC server context: {ex}", ex)
        
        self.log.info("IPC server has been shut down.")
# from enum import Enum

class EventArgs(dict):
    _is_empty = False
    
    def __init__(self, **kwargs):
        self.kwargs: dict = kwargs
        self._is_empty = False
        
        if kwargs is not None:
            for key in kwargs:
                self.__setattr__(key, kwargs[key])

EMPTY_ARGS = EventArgs()
EMPTY_ARGS._is_empty = True

class Event:
    def __init__(self, event_id):
        self.id = event_id
        self.subscribers: dict[object, list] = {}

    def subscribe(self, subscriber, delegate):
        if subscriber not in self.subscribers:
            self.subscribers[subscriber] = [delegate]
        else:
            self.subscribers[subscriber].append(delegate)

    def unsubscribe(self, subscriber, delegate = None):
        if subscriber in self.subscribers:
            if delegate is not None:
                self.subscribers[subscriber].remove(delegate)
                
                if len(self.subscribers[subscriber]) < 1:
                    del self.subscribers[subscriber]
            else:
                del self.subscribers[subscriber]

    def invoke(self, publisher, eargs: EventArgs):
        for subscriber in self.subscribers:
            for delegate in self.subscribers[subscriber]:
                delegate(publisher, self, eargs)


class EventManager:
    events: dict[object, Event] = {}
        
    @staticmethod
    def add_subscriber(subscriber, event_id, delegate = None):
        event = EventManager._add_event(event_id)
        event.subscribe(subscriber, delegate or subscriber._on_event)
        
    @staticmethod
    def remove_subscriber(subscriber, event_id, delegate = None):
        event = EventManager._add_event(event_id)
        event.unsubscribe(subscriber, delegate)
    
    @staticmethod
    def publish_event(publisher, event_id, eargs: EventArgs):
        event = EventManager._add_event(event_id)
        event.invoke(publisher, eargs)
    
    @staticmethod
    def _add_event(event_id) -> Event:
        if not event_id in EventManager.events:
            event = Event(event_id)
            EventManager.events[event_id] = event
            return event
        else:
            return EventManager.events[event_id]


class EventPublisher:
    def publish(self, event_id, eargs: EventArgs = EMPTY_ARGS, **kwargs):
        eargs = eargs or EventArgs(**kwargs)
        
        if eargs.kwargs is None:
            eargs.kwargs = kwargs
            
        EventManager.publish_event(self, event_id, eargs)
    

class EventSubscriber:
    def subscribe(self, event_id, delegate = None):
        EventManager.add_subscriber(self, event_id, delegate or self._on_event)
    
    def _on_event(self, publisher: EventPublisher, event: Event, eargs: EventArgs):
        pass

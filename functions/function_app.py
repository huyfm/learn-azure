import azure.functions as func
import time
import logging

app = func.FunctionApp()


@app.route(route="wh_handler", auth_level=func.AuthLevel.ANONYMOUS)
@app.queue_output(
    arg_name="msg",
    queue_name="gsk-webhook-queue", 
    connection="AzureWebJobsStorage"
)
def wh_handler(req: func.HttpRequest, msg: func.Out[str]) -> func.HttpResponse:
    req_type = req.headers.get("X-App-Request-Type", "")
    if req_type != "event":
        return func.HttpResponse("unsupported req type", status_code=400)
    
    try:
        req_body = req.get_json()
    except ValueError:
        return func.HttpResponse("body not found", status_code=400)

    event_id = req_body.get("event_id", -1)
    if event_id < 0:
        return func.HttpResponse("event_id < 0", status_code=400)
    

    logging.info(f"ws_handler: event {event_id} received")
    msg.set(f"event {event_id}")
    return func.HttpResponse("ok", status_code=200)


@app.queue_trigger(
    arg_name="msg",
    queue_name="gsk-webhook-queue",
    connection="AzureWebJobsStorage"
)
def queue_worker(msg: func.QueueMessage):
    message = msg.get_body().decode("utf-8")
    if message == "event 1":
        raise Exception

    # wait 0.5 seconds
    time.sleep(0.5)

    logging.info(f"worker: processed queue message: {message}")

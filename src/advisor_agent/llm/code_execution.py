
import atexit
import queue
from jupyter_client.manager import start_new_kernel, KernelManager
from jupyter_client.blocking.client import BlockingKernelClient

# Persistent kernel shared by tool executions
_kernel_manager = None
_kernel_client = None

def get_kernel() -> tuple[KernelManager, BlockingKernelClient]:
    global _kernel_manager, _kernel_client

    if _kernel_manager is None or _kernel_client is None:
        _kernel_manager, _kernel_client = start_new_kernel()  # defaults to "python3"

    return _kernel_manager, _kernel_client


def shutdown_kernel():
    global _kernel_manager, _kernel_client

    if _kernel_client is not None:
        _kernel_client.stop_channels()

    if _kernel_manager is not None:
        _kernel_manager.shutdown_kernel(now=True)

    _kernel_manager = None
    _kernel_client = None


atexit.register(shutdown_kernel)


def execute(code: str):
    km, kc = get_kernel()

    # Execute code in the persistent kernel
    msg_id = kc.execute(code, allow_stdin=False)

    stdout = []
    stderr = []
    had_error = False

    # Collect output until execution finishes
    while True:
        try:
            msg = kc.get_iopub_msg(timeout=120)
        except queue.Empty:
            km.interrupt_kernel()
            stderr.append("Execution timed out after 120 seconds.")
            had_error = True
            break

        # Ignore messages belonging to other executions
        if msg.get("parent_header", {}).get("msg_id") != msg_id:
            continue

        msg_type = msg["header"]["msg_type"]
        content = msg["content"]

        if msg_type == "stream":
            target = stdout if content["name"] == "stdout" else stderr
            target.append(content["text"])

        elif msg_type == "error":
            stderr.extend(content.get("traceback", []))
            had_error = True

        elif msg_type in ("execute_result", "display_data"):
            text = content.get("data", {}).get("text/plain")
            if text:
                stdout.append(text + "\n")

        elif msg_type == "status":
            if content.get("execution_state") == "idle":
                break

    return {
        "stdout": "".join(stdout),
        "stderr": "".join(stderr),
        "returncode": 1 if had_error else 0
    }

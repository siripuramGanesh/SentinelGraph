import os, time, uuid
try:
    from langfuse import Langfuse
    _lf = Langfuse()
except Exception:
    _lf = None

def lf_trace(name: str, inputs=None, outputs=None, meta=None):
    if not _lf:
        # fallback to stdout
        print(f"[LF-TRACE] name={name} inputs={inputs} outputs={str(outputs)[:120]} meta={meta}")
        return str(uuid.uuid4())
    with _lf.trace(name=name) as t:
        if inputs: t.log_input(inputs)
        if outputs: t.log_output(outputs)
        if meta: t.update(observation_metadata=meta)
        t.flush()
        return t.id

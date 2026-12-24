# zeaipc

Official Python SDK for **ZikriyonAI** by **ZEAIPC** (zero external dependencies).

## Install

```bash
pip install zeaipc
```

## Quick Start

```python
from zeaipc import ZikriyonAI

client = ZikriyonAI(api_key="sk-arc-YOUR_KEY")
print(client.chat("Namaste, tum kaun ho?"))
```

## Streaming

```python
from zeaipc import ZikriyonAI

client = ZikriyonAI(api_key="sk-arc-YOUR_KEY")
for chunk in client.stream("Apna intro 2 lines mein do"):
    print(chunk, end="", flush=True)
```

## Save API Key Locally

```python
from zeaipc import save_api_key, ZikriyonAI

save_api_key("sk-arc-YOUR_KEY")
client = ZikriyonAI()  # ~/.zeaipc/config.json ya ZIKRIYONAI_API_KEY env se load hoga
```

## List Models

```python
print(client.models())
```

Get your API key at https://zikriyonai.zeaipc.in/keys.

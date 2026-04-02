# TFLite Export Notes (Optional)

InsightFace models are typically distributed as ONNX graphs and are run via ONNX Runtime.
Direct conversion to TFLite may reduce quality and may not support all operators.

Recommended mobile strategy:
1. Keep server-side embedding extraction (best accuracy + easier updates).
2. Flutter app sends cropped/aligned faces over TLS to the `/search` endpoint.
3. If fully on-device is mandatory, evaluate MobileFaceNet/ArcFace variants already trained for TFLite.

This repository keeps a server-first architecture and can export embeddings as JSON for offline lookup demos.

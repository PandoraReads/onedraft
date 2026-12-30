Beat This! small0, exported for local inference from CPJKU/beat_this 1.1.0.
Source and license https://github.com/CPJKU/beat_this
Official checkpoint https://cloud.cp.jku.at/public.php/dav/files/7ik4RrBKTS273gp/small0.ckpt
SHA256 6074be2c4d490c5f6101fcc374a1ec72ae93456e23bb6019783b849f5dc7d47b

Exported in evaluation mode using torch 2.8 with torch.onnx.export, opset 18,
dynamo=False, input mel [1,1500,128], outputs beat and downbeat.
mel.npy contains LogMelSpect().spect_class.mel_scale.fb for NumPy inference.
The MIT notice applies to these model assets. No training audio is included.

import torch

print("PyTorch版本：", torch.__version__)
print("PyTorch绑定的CUDA版本：", torch.version.cuda)
print("CUDA是否可以使用：", torch.cuda.is_available())
print("GPU设备数量：", torch.cuda.device_count())
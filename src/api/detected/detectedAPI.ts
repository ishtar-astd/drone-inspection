import http from "./axios";

// 上传图片信息
export function uploadImage(data: any) {
  return http({
    url: "/upload_image",
    method: "post",
    data,
  });
}
export const uploadData = {
    bucket_name: "cloud",
    directory_path: "detected",
    image_path: "url", // 图片本地存储路径
}

// 获取图片下载外链
export function getImageUrl(bucket_name: string, image_path: string) {
  return http({
    url: "/get_image_url",
    method: "get",
    params: {
      bucket_name,
      image_path, // 图片minio存储路径
    },
  });
}

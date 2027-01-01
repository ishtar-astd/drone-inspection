import http from "./axios";

// 获取csrf-token
export async function getCsrfToken(data: any) {
  return http({
    url: "/api/csrf/",
    method: "get",
  });
}
// export function uploadImage(data: any) {
//   return http({
//     url: "/api/csrf/",
//     method: "get",
//     data,
//   });
// }
export function getKeyframe(data: any) {
  return http({
    url: "http://127.0.0.1:8004/test/",

  })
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

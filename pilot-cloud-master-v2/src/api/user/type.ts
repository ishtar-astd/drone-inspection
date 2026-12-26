//登录接口携带参数类型
export interface loginForm {
    username: string;
    password: string;
}
// 登录接口返回数据类型
interface dataType {
    token?: string,
    message?: string
    // token: string,
}

export interface loginResponseData {
    code: number;
    data: dataType
}
//定义服务器返回的用户信息相关数据类型
export interface userInfo {
    userId: number,
    avatar: string,
    username: string,
    password: string,
    desc: string,
    roles: string[],
    buttons: string[],
    routes: string[],
    token: string,
}
interface user {
    checkUser: userInfo
}
export interface userResponseData {
    code: number
    data: user
}
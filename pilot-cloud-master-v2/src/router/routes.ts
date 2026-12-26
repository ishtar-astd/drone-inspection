import { ERouterName } from '@/types/index'
import home from '@/views/home/index.vue'
//对外暴露路由
export const constantRoute = [
    // 重定向
    {
        path:'/',
        redirect: '/login',
        meta: { 
            title: '重定向',
            hidden: true,
        }
    },
    //登陆
    {

        path: '/login',
        name: 'login',//命名路由
        component: () => import('@/views/login/index.vue'),
        meta: {
            title: '登录',//菜单标题
            hidden: true,//代表标题在菜单中是否隐藏，true隐藏，false不隐藏
        }
    },
    // 航线预览
    {
        path: '/preview',
        name: 'preview',
        component: () => import('../views/AreaLineManager/showLine/showLineData.vue'),
        meta: {
            title: '航线预览',
            hidden: true,
        }
    },
    // 统计简报
    {
        path:'/report',
        name:'report',
        component:()=>import('../views/screen/components/top/staticInfo/staticInfo.vue'),
        meta:{
            title:'统计报告',
            hidden:true,
        }
    },
    // pilot
    {
        path: '/' + ERouterName.PILOT,
        name: ERouterName.PILOT,
        component: () => import('../views/page-pilot/pilot-index.vue'),
        meta:{
            hidden:true,
        }
    },
    {
        path: '/' + ERouterName.PILOT_HOME,
        component: () => import('../views/page-pilot/pilot-home.vue'),
        meta:{
            hidden:true,
        }
    },
    {
        path: '/' + ERouterName.PILOT_MEDIA,
        component: () => import('../views/page-pilot/pilot-media.vue'),
        meta:{
            hidden:true,
        }
    },
    {
        path: '/' + ERouterName.PILOT_LIVESHARE,
        component: () => import('../views/page-pilot/pilot-liveshare.vue'),
        meta:{
            hidden:true,
        }
    },
    {
        path: '/' + ERouterName.PILOT_BIND,
        component: () => import('../views/page-pilot/pilot-bind.vue'),
        meta:{
            hidden:true,
        }
    },
    {
        //首页，登陆成功展示数据
        path: "/",
        name: "layout",
        component: () => import('@/layout/index.vue'),
        meta: {
            title: '',
            hidden: false,
        },
        
        children: [
            {
                path: '/home',
                component: home,
                meta: {
                    title: '首页',
                    hidden: false,
                    icon: 'HomeFilled'
                }
            },
        ]
    },

    // 测试路由tcy
    {
        path: '/tcytest',
        name: 'tcyTest',
        component: () => import('@/components/Test/机场无人机直播.vue'),
        meta: {
            title: '测试',
            hidden: true,
            icon: 'SetUp'
        }
    },
    // 测试推流
    {
        path: '/tcy',
        name: 'tcy',
        component: () => import('@/views/home/component/remoteDebugging.vue'),
        meta: {
            title: '测试',
            hidden: true,
            icon: 'SetUp'
        }
    },
    // 测试路由tcy1
    {
        path: '/tcytest1',
        name: 'tcyTest1',
        component: () => import('@/components/Test/Django_test.vue'),
        meta: {
            title: '测试',
            hidden: true,
            icon: 'SetUp'
        }
    },
    // 测试路由
    {
        path: '/test',
        name: 'Test',
        component: () => import('@/components/Test/拉流测试.vue'),
        meta: {
            title: '测试',
            hidden: true,
            icon: 'SetUp'
        }
    },
        {
        path: '/test2',
        name: 'Test2',
        component: () => import('@/components/Test/第八次测试.vue'),
        meta: {
            title: '测试2',
            hidden: true,
            icon: 'SetUp'
        }
    },
    {
        path: '/test3',
        name: 'Test3',
        component: () => import('@/components/Test/flightTask.vue'),
        meta: {
            title: '航线下发测试',
            hidden: true,
            icon: 'SetUp'
        }
    },
         // 航线和空域管理 route_area_manage
         {
            path: '/route_area_manage',
            component: () => import('@/layout/index.vue'),
            name: 'Route_area_manage',
            meta: {
                hidden: false,
                title: '航线空域管理',
                icon: 'MessageBox',
            },
            redirect: '/lineAreaManage/line',
            children: [
                {
                    path:'/lineAreaManage/line',
                    component:()=>import('../views/AreaLineManager/histroyManage.vue'),
                    name:'LineM',
                    meta:{
                        title:'历史航线管理',
                        icon:'Link'
                    }
                },
                {
                    path:'/lineAreaManage/Area',
                    component:()=>import('../views/AreaLineManager/areaMangment.vue'),
                    name:'AreaM',
                    meta:{
                        title:'空域管理',
                        icon:'Cpu'
                    }},
                
            ]
        },
    // 航线规划 route_plane
    {
        path: '/route_plane',
        component: () => import('@/layout/index.vue'),  
        name: 'Route_plane',
        meta: {
            hidden: false,
            title: '航线规划',
            icon: 'Promotion',
        },
        redirect: '/planeRoute/line',
        children: [
            {
                path: '/planeRoute/inspection-demo',
                name: 'BuildingInspectionDemo',
                redirect: { name: 'EditLine', query: { inspection: '1' } },
                meta: { title: '违建巡检演示', icon: 'VideoPlay' }
            },
            {
                path: '/planeRoute/video-inspection',
                name: 'VideoInspection',
                component: () => import('../views/planeRoute/VideoInspection.vue'),
                meta: { title: '视频检测', icon: 'VideoCamera' }
            },
            {
                path:'/planeRoute/dangerArea',
                component:()=>import ('../views/planeRoute/Management/Line/drawDangerArea.vue'),
                name:'DangerArea',
                meta:{
                    title:'绘制建筑巡检区',
                    icon:'PictureRounded'
                }
            },
            {
                path:'/planeRoute/editLine',
                component:()=>import('../views/planeRoute/Management/Line/LineIndex.vue'),
                name:'EditLine',
                meta:{
                    title:'二维航线规划',
                    icon:'LocationInformation'
                }
            },
            {
                path:'/planeRoute/area',
                component:()=>import('../views/planeRoute/Management/Area/AreaIndex.vue'),
                name:'Area',
                meta:{
                    title:'三维航线规划',
                    icon:'MapLocation'
                }
            },     
              {
                path:'/planeRoute/buildingRoute',
                component:()=>import('../views/planeRoute/Management/buildingroute/route_3d.vue'),
                name:'BuildingRoute',
                meta:{
                    title:'立面航线规划',
                    icon:'MapLocation'
                }
            },
            {
                path:'/planeRoute/line',
                component:()=>import('../views/planeRoute/FixedLine/fixedIndex.vue'),
                name:'Line',
                meta:{
                    title:'模拟飞行',
                    icon:'Position'
                }
            },
          
        ]
    },

    // // 数字大屏
    // {
    //     path: '/screen',
    //     name: 'Screen',
    //     component: () => import('@/views/screen/index.vue'),
    //     meta: {
    //         title: '数字大屏',
    //         hidden: false,
    //         icon: 'SetUp'
    //     }
    // },
    // 无人机控制uavControl
    {
        path: '/uav_control',
        component: () => import('@/views/uavControl/index.vue'),
        name: 'Uav_control',
        meta: {
            hidden: true,
            title: '无人机控制',
            icon: 'SetUp',
        },
    },
    //数据分析路由
    // 数据分析screen
    {
        path: '/data_analysis',
        component: () => import('@/layout/index.vue'),
        children: [
            {
                path: '/data_analysis',
                component: () => import('../views/FlightReport/flightReport.vue'),
                name: 'Data_analysis',
                meta: { title: '数据管理与分析', icon: 'Platform' },
            },
        ],
    },
    // 数字大屏
    {
        path: '/screen',
        component: () => import('../views/screen/index.vue'),
        name: 'Screen',
        meta: {
            hidden: true,
            title: '数字大屏',
            icon: 'Screen',
        },
    },
    // 404
    {
        path: "/404",
        name: "404",
        component: () => import('@/views/404/index.vue'),
        meta: {
            title: '404',
            hidden: true,
        },
    },
      //任意路由
    {
      
        path: '/:pathMatch(.*)*',
        name: 'Any',
        redirect: '/404',
        meta: {
            title: '404',
            hidden: true,
        },
    },
    //帮助
    {
        path: '/acl',
        component: () => import('@/layout/index.vue'),
        name: 'Acl',
        meta: {
            title: '信息管理',
            icon: 'HelpFilled',
        },
        redirect: '/acl/user',
        children: [
            {
                path: '/acl/user',
                component: () => import('@/views/acl/user/index.vue'),
                name: 'User',
                meta: {
                    title: '用户管理',
                    icon: 'User',
                },
            },
            {
                path: '/acl/role',
                component: () => import('@/views/acl/role/index.vue'),
                name: 'Role',
                meta: {
                    title: '角色管理',
                    icon: 'UserFilled',
                },
            },
            {
                path: '/acl/media',
                component: () => import('@/views/acl/media/media.vue'),
                name: 'Media',
                meta: {
                    title: '媒体管理',
                    icon: 'MessageBox',
                },
            },
            {
                path: '/acl/permission',
                component: () => import('@/views/acl/permission/index.vue'),
                name: 'Permission',
                meta: {
                    title: '拍摄管理',
                    icon: 'Monitor',
                    // hidden: true,
                },
            },
            {
                path:'/acl/judge',
                component:()=>import('@/views/acl/jugging/jugging.vue'),
                name:'Judge',
                meta:{
                    title:'审核管理',
                    icon:'Aim'
                }
            }
        ],
    },

]

import axios from 'axios'
import store from './store/store';

const axiosInApp = axios.create({
    headers: {
        "Content-Type": "application/json",
    },
    transformRequest: [
        (data) => {
            const storeUrl = window.llm_settings?.store_url;

            // Đảm bảo `data` là object, tránh lỗi nếu `null` hoặc `undefined`
            const requestData = typeof data === "object" && data !== null ? data : {};

            // Chỉ thêm `store_url` nếu nó tồn tại
            const params = requestData.params || {};
            if (storeUrl) {
                params.store_url = storeUrl;
                params.referer = window.location.href;
            }

            return JSON.stringify({
                jsonrpc: 2.0,
                ...requestData,
                params,
            });
        },
    ],
});

axiosInApp.interceptors.request.use(function (config) {
    const sessionToken = store.getters.getSessionToken; // Lấy token từ store
    if (sessionToken) {
        config.headers['Authorization'] = `Bearer ${sessionToken}`;
    }
    return config;
}, function (error) {
    console.log(error);
    return Promise.reject(error);
});

// Auto catch error và format dữ liệu response
axiosInApp.interceptors.response.use(
    (response) => {
        let res = response.data.result
        if (res.error) {
            shopify.toast.show(res.error, {isError: true});
        } else if (res.message) {
            shopify.toast.show(res.message);
        } else if (res.warning) {
            shopify.toast.show(res.warning, {isError: true});
        }
        return res
    },
    (error) => {
        console.error(error);
    }
);

export default axiosInApp;
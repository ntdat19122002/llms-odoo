import {h, createApp} from 'vue/dist/vue.esm-bundler'
import App from './App.vue'
import {Redirect} from '@shopify/app-bridge/actions'
import 'ant-design-vue/dist/antd.css'
import {createApp as createAppBridge} from '@shopify/app-bridge'
import {getSessionToken} from "@shopify/app-bridge/utilities";
import PolarisVue from '@ownego/polaris-vue'
import '@ownego/polaris-vue/dist/style.css'
import '../static/css/in_app/main.css'
import store from "./store/store";

let app = createApp({
    name: 'App',
    render: () => {
        return h(App)
    }
})

let url = new URL(location.href)
let hasPassword = url.searchParams.has('password_master')

if (hasPassword) {
    if (url.searchParams.get('password_master') == window.llm_current_time) {
        app.use(store).use(PolarisVue).mount('#llms_txt-app')
    }
} else {
    const appBridge = createAppBridge({
        apiKey: window.llm_settings.k,
        host: new URLSearchParams(location.search).get("host"),
        forceRedirect: true
    })

    // Get the session token before mounting
    getSessionToken(appBridge)
        .then(token => {
           store.commit('setSessionToken', token);
        })
        .then(() => {
            let redirect_element = document.getElementById('llms_txt-redirect')
            if (redirect_element) {
                if (typeof (window.llm_redirect) !== 'undefined') {
                    const redirectAppBridge = Redirect.create(appBridge)
                    redirectAppBridge.dispatch(Redirect.Action.REMOTE, window.llm_redirect)
                }
            }
            return appBridge.getState()
        })
        .then(() => {
                app.use(store).use(PolarisVue).mount('#llms_txt-app')
            })
}

window.llm_current_time = Date.now()
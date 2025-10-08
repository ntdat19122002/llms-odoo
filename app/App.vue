<template>
    <AppProvider :i18n="locales">
        <div>
            <!-- Shopify menu in app -->
            <ui-nav-menu>
                <a @click="handleNavigation('dashboard')" href="/shopify/llms_txt/dashboard" rel="home">Dasboard</a>
            </ui-nav-menu>
        </div>

        <div class="main">
            <div class="content">
                <Dashboard v-if="$store.state.page=='Dashboard'"/>
                <ContentSetting v-if="$store.state.page=='ContentSetting'"/>
                <AIModels v-if="$store.state.page=='AIModels'"/>
            </div>
        </div>
    </AppProvider>
</template>

<script>
import locales from '@ownego/polaris-vue/dist/locales/en.json';
import Dashboard from './views/Home/Dashboard.vue'
import {Link, AppProvider} from "@ownego/polaris-vue";
import ContentSetting from "./views/Home/ContentSetting.vue";
import AIModels from "./views/Home/AIModels.vue";

export default {
    components: {AIModels, ContentSetting, Link, Dashboard, AppProvider},
    data() {
        return {
            locales: locales,
            pathToComponent:{
                '/shopify/llms_txt/dashboard': 'Dashboard',
            }
        }
    },
    methods: {
        read_params() {
            const path = window.location.pathname;
            try {
                console.log(path)
                const component = this.pathToComponent[path];
                if (component) {
                    this.$store.state.page = component
                }
            } catch (error) {
                console.error('Navigation error:', error);
            }
        },
        handleNavigation(path) {
            this.$store.state.page = this.pathToComponent['/shopify/llms_txt/'+path]
            this.currentPage = path
            let dataString = window.location.href
            let parts = dataString.split('/')
            event.preventDefault()
            history.pushState(null, '', this.currentPage + '?' + parts[parts.length - 1].split('?')[1])
        },
    },
    mounted() {
        this.read_params()
    }
}
</script>
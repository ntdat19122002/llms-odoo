<template>
    <Page title="AI models" :backAction="{ onAction: goBack }">
        <Card>
            <CardSection>
                <FormLayout>
                    <Checkbox
                        v-for="(checked, modelName) in AIModels"
                        :key="modelName" :label="modelName"
                        v-model="AIModels[modelName]"
                        :checked="AIModels[modelName]"
                    />
                </FormLayout>
            </CardSection>
        </Card>
        <FooterButton class="mt-16" @save="save" :disabled="!isDirty"></FooterButton>
    </Page>
    <ui-save-bar id="save-bar">
        <button variant="primary" @click="save">Save</button>
        <button @click="discard">Discard</button>
    </ui-save-bar>
</template>

<script>
import FooterButton from '@/components/Button/FooterButton.vue';
import axios from '@/axios';

export default {
    components: { FooterButton },
    data() {
        return {
            AIModels: {
                ChatGPT: false,
                Claude: false,
                Gemini: false,
                Perplexity: false,
                DeepSeek: false,
            },
            initialAIModels: {
                ChatGPT: false,
                Claude: false,
                Gemini: false,
                Perplexity: false,
                DeepSeek: false,
            },
        };
    },
    async mounted() {
        await axios.post('/llm/ai_models').then(response => {
            this.AIModels = response.setting;
            this.initialAIModels = JSON.parse(JSON.stringify(response.setting));
        });
    },
    methods: {
        goBack() {
            const saveBar = document.getElementById('save-bar');
            saveBar?.hide();
            this.$store.state.page='Dashboard';
        },
        save() {
            axios.post('/llm/ai_models/update', {
                params:{
                    AIModels: this.AIModels
                }
            }).then(() => {
                this.initialAIModels = JSON.parse(JSON.stringify(this.AIModels));
                const saveBar = document.getElementById('save-bar');
                saveBar?.hide();
            });
        },
        discard() {
            this.content = JSON.parse(JSON.stringify(this.initialContent));
            const saveBar = document.getElementById('save-bar');
            saveBar?.hide();
        }
    },
    computed: {
        isDirty() {
            const dirty = JSON.stringify(this.AIModels) !== JSON.stringify(this.initialAIModels)
            const saveBar = document.getElementById('save-bar');
            if (saveBar) {
                if (dirty) {
                    saveBar.show();
                } else {
                    saveBar.hide();
                }
            }
            return dirty;
        }
    },
};
</script>

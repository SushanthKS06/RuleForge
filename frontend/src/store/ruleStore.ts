import { create } from 'zustand';

interface RuleState {
    currentRuleDsl: string;
    isEditorDirty: boolean;
    llmSuggestions: any[];

    setRuleDsl: (dsl: string) => void;
    applyLlmSuggestion: (suggestion: any) => void;
    clearState: () => void;
}

export const useRuleStore = create<RuleState>((set) => ({
    currentRuleDsl: '{\n  "logic_group": {\n    "logic": "AND",\n    "conditions": []\n  },\n  "actions": []\n}',
    isEditorDirty: false,
    llmSuggestions: [],

    setRuleDsl: (dsl) => set({ currentRuleDsl: dsl, isEditorDirty: true }),

    applyLlmSuggestion: (suggestion) => set((state) => ({
        currentRuleDsl: JSON.stringify({
            logic_group: suggestion.logic_group,
            actions: suggestion.actions
        }, null, 2),
        isEditorDirty: true
    })),

    clearState: () => set({
        currentRuleDsl: '{\n  "logic_group": {\n    "logic": "AND",\n    "conditions": []\n  },\n  "actions": []\n}',
        isEditorDirty: false,
        llmSuggestions: []
    })
}));

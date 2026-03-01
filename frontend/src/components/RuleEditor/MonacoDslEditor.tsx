import React, { useRef } from 'react';
import Editor, { useMonaco } from '@monaco-editor/react';
import { useRuleStore } from '../../store/ruleStore';

export const MonacoDslEditor: React.FC = () => {
    const { currentRuleDsl, setRuleDsl } = useRuleStore();
    const monaco = useMonaco();

    const handleEditorChange = (value: string | undefined) => {
        if (value) setRuleDsl(value);
    };

    // Quick formatting and JSON validation handled by Monaco natively when language="json"

    return (
        <div className="h-full w-full border border-gray-700 rounded-md overflow-hidden">
            <Editor
                height="600px"
                defaultLanguage="json"
                theme="vs-dark"
                value={currentRuleDsl}
                onChange={handleEditorChange}
                options={{
                    minimap: { enabled: false },
                    fontSize: 14,
                    formatOnPaste: true,
                    quickSuggestions: true,
                    wordWrap: "on",
                }}
            />
        </div>
    );
};

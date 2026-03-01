import React, { useState } from 'react';
import { useMutation } from '@tanstack/react-query';
import { useRuleStore } from '../../store/ruleStore';

// Note: In real setup, extract this to `api/queries.ts`
const fetchLlmSuggestion = async (prompt: string) => {
    const response = await fetch('http://localhost:8000/api/v1/llm/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ natural_language_rule: prompt })
    });
    if (!response.ok) throw new Error("Failed to generate rule");
    return response.json();
};

export const LlmChat: React.FC = () => {
    const [prompt, setPrompt] = useState("");
    const applyLlmSuggestion = useRuleStore(state => state.applyLlmSuggestion);

    const mutation = useMutation({
        mutationFn: fetchLlmSuggestion,
        onSuccess: (data) => {
            applyLlmSuggestion(data);
            setPrompt("");
        }
    });

    return (
        <div className="flex flex-col h-full bg-gray-900 border-l border-gray-700 p-4 shrink-0 w-96 text-white">
            <h2 className="text-xl font-bold mb-4">Rule Assistant 🪄</h2>

            <div className="flex-1 overflow-y-auto mb-4 space-y-4 text-sm">
                <div className="p-3 bg-gray-800 rounded-lg shadow-sm">
                    Hi! Describe a business rule in natural language, and I'll generate the DSL for you.
                </div>
                {mutation.isPending && (
                    <div className="p-3 bg-blue-900/40 border border-blue-700 rounded-lg animate-pulse">
                        Thinking... (Groq is fast!)
                    </div>
                )}
                {mutation.isError && (
                    <div className="p-3 bg-red-900/40 border border-red-700 rounded-lg text-red-200">
                        Error: {mutation.error?.message}
                    </div>
                )}
                {mutation.isSuccess && mutation.data && (
                    <div className="p-3 bg-green-900/20 border border-green-700 rounded-lg text-green-200">
                        <span className="font-bold">Confidence:</span> {Math.round(mutation.data.confidence_score * 100)}%
                        <br />
                        <span className="block mt-2 italic text-gray-300">"{mutation.data.explanation}"</span>
                    </div>
                )}
            </div>

            <form
                onSubmit={(e) => {
                    e.preventDefault();
                    if (prompt.trim()) mutation.mutate(prompt);
                }}
                className="flex gap-2"
            >
                <input
                    type="text"
                    value={prompt}
                    onChange={(e) => setPrompt(e.target.value)}
                    placeholder="E.g., Flag VIP users over 50k..."
                    className="flex-1 bg-gray-800 border border-gray-700 rounded px-3 py-2 text-sm focus:outline-none focus:border-blue-500"
                    disabled={mutation.isPending}
                />
                <button
                    type="submit"
                    className="bg-blue-600 hover:bg-blue-500 text-white px-4 py-2 rounded text-sm font-semibold transition-colors disabled:opacity-50"
                    disabled={mutation.isPending || !prompt.trim()}
                >
                    Generate
                </button>
            </form>
        </div>
    );
};

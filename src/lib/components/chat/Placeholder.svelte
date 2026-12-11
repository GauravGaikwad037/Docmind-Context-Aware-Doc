<script lang="ts">
	import { toast } from 'svelte-sonner';
	import { marked } from 'marked';
	import DOMPurify from 'dompurify';

	import { onMount, getContext, tick, createEventDispatcher } from 'svelte';
	import { blur, fade } from 'svelte/transition';
	import { goto } from '$app/navigation';

	const dispatch = createEventDispatcher();

	import { updateFolderById } from '$lib/apis/folders';

	import {
		config,
		user,
		models as _models,
		temporaryChatEnabled,
		selectedFolder
	} from '$lib/stores';
	import { refreshChatList, refreshFolderChatLists } from '$lib/stores/chatList';
	import { sanitizeResponseContent, extractCurlyBraceWords } from '$lib/utils';
	import {
		resolveLocalizedModelDescription,
		resolveLocalizedModelName,
		resolveLocalizedModelPromptSuggestions,
		resolveLocalizedPromptSuggestions
	} from '$lib/utils/localizedContent';
	import { WEBUI_API_BASE_URL, WEBUI_BASE_URL } from '$lib/constants';

	import Suggestions from './Suggestions.svelte';
	import Tooltip from '$lib/components/common/Tooltip.svelte';
	import EyeSlash from '$lib/components/icons/EyeSlash.svelte';
	import Document from '$lib/components/icons/Document.svelte';
	import DocumentArrowUp from '$lib/components/icons/DocumentArrowUp.svelte';
	import MessageInput from './MessageInput.svelte';
	import FolderPlaceholder from './Placeholder/FolderPlaceholder.svelte';
	import FolderTitle from './Placeholder/FolderTitle.svelte';

	const i18n: any = getContext('i18n');

	export let createMessagePair: Function;
	export let stopResponse: Function;

	export let autoScroll = false;

	export let atSelectedModel: Model | undefined;
	export let selectedModels: [''];

	export let history;

	export let prompt = '';
	export let files = [];
	export let messageInput = null;

	export let selectedToolIds = [];
	export let selectedSkillIds = [];
	export let selectedFilterIds = [];
	export let pendingOAuthTools = [];

	export let showCommands = false;

	export let imageGenerationEnabled = false;
	export let codeInterpreterEnabled = false;
	export let webSearchEnabled = false;
	export let toolApprovalMode = 'full';
	export let onToolApprovalModeChange: Function = () => {};
	export let oauthRedirectHandler: Function = () => {};

	export let onUpload: Function = (e) => {};
	export let onUpdate: (data?: { file?: any }) => void = () => {};
	export let onSelect = (e) => {};
	export let onChange = (e) => {};
	export let onWebSearchToggle: Function = () => {};
	export let messageQueue: { id: string; prompt: string; files: any[] }[] = [];
	export let onQueueSendNow: (id: string) => void = () => {};
	export let onQueueEdit: (id: string) => void = () => {};
	export let onQueueDelete: (id: string) => void = () => {};
	export let askUser = {
		show: false,
		questions: [],
		allowOther: true,
		timeoutMs: null,
		onConfirm: (_value: any) => {},
		onCancel: () => {}
	};

	export let dragged = false;

	let models = [];
	export let selectedModelIdx = 0;
	let selectedModel;
	let selectedModelName = '';
	let selectedModelDescription = '';
	let selectedSuggestionPrompts = [];

	$: models = selectedModels.map((id) => $_models.find((m) => m.id === id));
	$: selectedModel = atSelectedModel ?? models[selectedModelIdx];
	$: selectedModelName = resolveLocalizedModelName(selectedModel, $i18n.language);
	$: selectedModelDescription = resolveLocalizedModelDescription(selectedModel, $i18n.language);
	$: selectedSuggestionPrompts =
		resolveLocalizedModelPromptSuggestions(atSelectedModel, $i18n.language) ??
		resolveLocalizedModelPromptSuggestions(models[selectedModelIdx], $i18n.language) ??
		resolveLocalizedPromptSuggestions(
			$config?.default_prompt_suggestions,
			$config?.default_prompt_suggestions_i18n ?? {},
			$i18n.language,
			(key) => $i18n.t(key)
		);

	// True when viewing a shared folder the current user doesn't own AND lacks write access
	$: folderReadOnly =
		$selectedFolder != null &&
		$selectedFolder.user_id !== $user?.id &&
		!$selectedFolder.write_access;

	const addDocumentsHandler = () => {
		const input = document.getElementById('files-input') as HTMLInputElement | null;
		if (input) {
			input.click();
		} else {
			const menuBtn = document.getElementById('input-menu-button');
			menuBtn?.click();
		}
	};

	const browseDocumentsHandler = () => {
		goto('/workspace/knowledge');
	};
</script>

<div class="m-auto w-full max-w-4xl px-4 @2xl:px-8 py-8 text-center flex flex-col justify-center items-center">
	{#if $temporaryChatEnabled}
		<Tooltip
			content={$i18n.t("This chat won't appear in history and your messages will not be saved.")}
			className="w-full flex justify-center mb-2"
			placement="top"
		>
			<div class="flex items-center gap-1.5 text-slate-500 text-xs my-1 w-fit bg-slate-100 dark:bg-slate-800/60 px-2.5 py-1 rounded-md border border-slate-200 dark:border-slate-700">
				<EyeSlash strokeWidth="2" className="size-3.5" />{$i18n.t('Temporary Chat')}
			</div>
		</Tooltip>
	{/if}

	<div class="w-full flex flex-col justify-center items-center">
		{#if $selectedFolder}
			<FolderTitle
				folder={$selectedFolder}
				readOnly={folderReadOnly}
				onUpdate={async () => {
					await Promise.all([refreshChatList(localStorage.token), refreshFolderChatLists(null)]);
				}}
				onDelete={async () => {
					await Promise.all([refreshChatList(localStorage.token), refreshFolderChatLists(null)]);
					selectedFolder.set(null);
				}}
			/>
		{:else}
			<!-- DocMind Branding Header -->
			<div class="flex flex-col items-center justify-center mb-6 text-center" in:fade={{ duration: 150 }}>
				<div class="size-10 rounded-lg bg-blue-600 text-white flex items-center justify-center font-bold text-sm shadow-xs mb-3 tracking-tight">
					DM
				</div>
				<h1 class="text-xl font-bold text-slate-900 dark:text-slate-100 tracking-tight">
					DOCMIND
				</h1>
				<div class="text-xs font-medium text-slate-500 dark:text-slate-400 mt-1">
					Intelligent Document Understanding
				</div>
				<div class="text-sm font-semibold text-slate-800 dark:text-slate-200 mt-3">
					{$i18n.t('Start a conversation')}
				</div>
				<div class="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
					{$i18n.t('Ask questions about your documents and retrieve grounded evidence.')}
				</div>

				<!-- Selected Model Pill -->
				{#if selectedModelName}
					<div class="mt-2.5 inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-md text-[0.6875rem] font-medium bg-slate-100 dark:bg-slate-800/80 text-slate-600 dark:text-slate-300 border border-slate-200 dark:border-slate-700/60">
						<span class="size-1.5 rounded-full bg-blue-600"></span>
						<span>{selectedModelName}</span>
					</div>
				{/if}
			</div>
		{/if}

		<!-- Primary Composer Container -->
		<div class="text-base font-normal max-w-3xl w-full {atSelectedModel ? 'mt-1' : ''}">
			{#if !($selectedFolder && folderReadOnly)}
				<MessageInput
					bind:this={messageInput}
					{history}
					bind:selectedModels
					bind:files
					bind:prompt
					bind:autoScroll
					bind:selectedToolIds
					bind:selectedSkillIds
					bind:selectedFilterIds
					bind:imageGenerationEnabled
					bind:codeInterpreterEnabled
					bind:webSearchEnabled
					bind:atSelectedModel
					bind:showCommands
					bind:dragged
					{pendingOAuthTools}
					{oauthRedirectHandler}
					{toolApprovalMode}
					{onToolApprovalModeChange}
					{stopResponse}
					{createMessagePair}
					placeholder={$i18n.t('Ask anything about your documents...')}
					{onChange}
					{onUpload}
					{onUpdate}
					{messageQueue}
					{onQueueSendNow}
					{onQueueEdit}
					{onQueueDelete}
					{askUser}
					{onWebSearchToggle}
					on:chatVariables
					on:submit={(e) => {
						dispatch('submit', e.detail);
					}}
				/>
			{/if}
		</div>

		<!-- Quick Actions Row -->
		{#if !$selectedFolder && !($selectedFolder && folderReadOnly)}
			<div class="flex flex-wrap items-center justify-center gap-2 mt-3 max-w-3xl w-full" in:fade={{ duration: 150, delay: 50 }}>
				<button
					type="button"
					id="quick-action-upload-doc"
					class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md text-xs font-medium bg-white dark:bg-slate-800/90 text-slate-700 dark:text-slate-200 border border-slate-200 dark:border-slate-700 hover:border-blue-500 hover:text-blue-600 dark:hover:border-blue-500 dark:hover:text-blue-400 transition-colors shadow-2xs cursor-pointer"
					on:click={addDocumentsHandler}
					aria-label={$i18n.t('Upload Document')}
				>
					<DocumentArrowUp className="size-3.5 text-blue-600 dark:text-blue-400" />
					<span>{$i18n.t('Upload Document')}</span>
				</button>

				<button
					type="button"
					id="quick-action-browse-docs"
					class="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md text-xs font-medium bg-white dark:bg-slate-800/90 text-slate-700 dark:text-slate-200 border border-slate-200 dark:border-slate-700 hover:border-blue-500 hover:text-blue-600 dark:hover:border-blue-500 dark:hover:text-blue-400 transition-colors shadow-2xs cursor-pointer"
					on:click={browseDocumentsHandler}
					aria-label={$i18n.t('Documents')}
				>
					<Document className="size-3.5 text-slate-500 dark:text-slate-400" />
					<span>{$i18n.t('Documents')}</span>
				</button>
			</div>
		{/if}
	</div>

	{#if $selectedFolder}
		<div class="mx-auto px-4 md:max-w-3xl md:px-6 min-h-62 mt-4" in:fade={{ duration: 200, delay: 200 }}>
			<FolderPlaceholder folder={$selectedFolder} />
		</div>
	{:else}
		<!-- Documents Empty State Area (when no files attached) -->
		{#if files.length === 0}
			<div class="mt-6 border border-slate-200 dark:border-slate-800 rounded-lg p-4 bg-white dark:bg-[#111827] shadow-2xs text-center max-w-md mx-auto w-full transition-colors" in:fade={{ duration: 150, delay: 100 }}>
				<div class="size-7 rounded-md bg-blue-50 dark:bg-blue-950/40 text-blue-600 dark:text-blue-400 flex items-center justify-center mx-auto mb-2 border border-blue-100 dark:border-blue-900/40">
					<Document className="size-3.5" />
				</div>
				<h3 class="text-xs font-semibold text-slate-800 dark:text-slate-200 mb-0.5">
					{$i18n.t('No documents attached')}
				</h3>
				<p class="text-[0.6875rem] text-slate-500 dark:text-slate-400 max-w-xs mx-auto leading-relaxed">
					{$i18n.t('Upload a document or query an existing collection to begin grounded retrieval and evidence verification.')}
				</p>
			</div>
		{/if}

		<!-- Suggestions Area -->
		{#if selectedSuggestionPrompts && selectedSuggestionPrompts.length > 0}
			<div class="mx-auto max-w-2xl mt-4 w-full" in:fade={{ duration: 200, delay: 200 }}>
				<Suggestions suggestionPrompts={selectedSuggestionPrompts} inputValue={prompt} {onSelect} />
			</div>
		{/if}
	{/if}
</div>

<script>
	import { toast } from 'svelte-sonner';

	import { goto } from '$app/navigation';
	import { getContext } from 'svelte';
	const i18n = getContext('i18n');

	import { user } from '$lib/stores';
	import { createNewKnowledge } from '$lib/apis/knowledge';

	import AccessControl from '../common/AccessControl.svelte';
	import Spinner from '$lib/components/common/Spinner.svelte';
	import XMark from '$lib/components/icons/XMark.svelte';

	export let modal = false;
	/** @type {() => void | Promise<void>} */
	export let onBack = () => goto('/workspace/knowledge');
	/** @type {(knowledge: { id: string }) => void | Promise<void>} */
	export let onCreated = (knowledge) => goto(`/workspace/knowledge/${knowledge.id}`);

	let loading = false;

	let name = '';
	let description = '';
	/** @type {{ id?: string; principal_type: 'user' | 'group'; principal_id: string; permission: 'read' | 'write' }[]} */
	let accessGrants = [];

	const submitHandler = async () => {
		loading = true;

		if (name.trim() === '' || description.trim() === '') {
			toast.error($i18n.t('Please fill in all fields.'));
			name = '';
			description = '';
			loading = false;
			return;
		}

		const res = await createNewKnowledge(localStorage.token, name, description, accessGrants).catch(
			(e) => {
				toast.error(`${e}`);
			}
		);

		if (res) {
			toast.success($i18n.t('Knowledge created successfully.'));
			await onCreated(res);
		}

		loading = false;
	};
</script>

<div class="w-full max-h-full">
	{#if modal}
		<div class="flex justify-between items-center text-slate-800 dark:text-slate-100 px-5 pt-4 pb-3 border-b border-slate-200 dark:border-slate-800">
			<h3 class="text-sm font-semibold">{$i18n.t('New Document Collection')}</h3>
			<button
				class="p-1 rounded-lg text-slate-400 hover:text-slate-600 dark:hover:text-slate-200 transition cursor-pointer"
				aria-label={$i18n.t('Close')}
				type="button"
				on:click={() => {
					onBack();
				}}
			>
				<XMark className="size-4" />
			</button>
		</div>
	{:else}
		<button
			class="flex items-center gap-1.5 text-xs text-slate-500 hover:text-slate-800 dark:hover:text-slate-200 transition cursor-pointer"
			on:click={() => {
				onBack();
			}}
		>
			<svg
				xmlns="http://www.w3.org/2000/svg"
				viewBox="0 0 20 20"
				fill="currentColor"
				class="w-4 h-4"
			>
				<path
					fill-rule="evenodd"
					d="M17 10a.75.75 0 01-.75.75H5.612l4.158 3.96a.75.75 0 11-1.04 1.08l-5.5-5.25a.75.75 0 010-1.08l5.5-5.25a.75.75 0 111.04 1.08L5.612 9.25H16.25A.75.75 0 0117 10z"
					clip-rule="evenodd"
				/>
			</svg>
			<div class="font-medium text-xs">{$i18n.t('Back')}</div>
		</button>
	{/if}

	<form
		class="flex flex-col {modal ? 'px-5 py-4' : 'max-w-lg mx-auto mt-10 mb-10'}"
		on:submit|preventDefault={() => {
			submitHandler();
		}}
	>
		<div class="w-full flex flex-col {modal ? '' : 'justify-center'}">
			{#if !modal}
				<div class="text-xl font-bold text-slate-900 dark:text-slate-100 mb-3">
					{$i18n.t('Create Document Collection')}
				</div>
			{/if}

			<div class="w-full flex flex-col gap-3">
				<div class="w-full">
					<label class="block text-xs font-medium text-slate-700 dark:text-slate-300 mb-1">
						{$i18n.t('Collection Name')}
					</label>

					<div class="w-full">
						<input
							class="w-full rounded-xl py-2 px-3 text-xs bg-slate-50 dark:bg-[#111827] border border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100 outline-hidden focus:border-blue-500 transition-colors placeholder:text-slate-400"
							type="text"
							bind:value={name}
							placeholder={$i18n.t('e.g. Research Papers, Legal Contracts, Q3 Reports')}
							required
						/>
					</div>
				</div>

				<div>
					<label class="block text-xs font-medium text-slate-700 dark:text-slate-300 mb-1">
						{$i18n.t('Description')}
					</label>

					<div class="w-full">
						<textarea
							class="w-full resize-none rounded-xl py-2 px-3 text-xs bg-slate-50 dark:bg-[#111827] border border-slate-200 dark:border-slate-800 text-slate-900 dark:text-slate-100 outline-hidden focus:border-blue-500 transition-colors placeholder:text-slate-400"
							rows={modal ? 4 : 4}
							bind:value={description}
							placeholder={$i18n.t('Describe the contents and purpose of this document collection')}
							required
						></textarea>
					</div>
				</div>
			</div>
		</div>

		<div class="mt-3">
			<AccessControl
				bind:accessGrants
				accessRoles={['read', 'write']}
				share={$user?.permissions?.sharing?.knowledge || $user?.role === 'admin'}
				sharePublic={$user?.permissions?.sharing?.public_knowledge || $user?.role === 'admin'}
				shareUsers={($user?.permissions?.access_grants?.allow_users ?? true) ||
					$user?.role === 'admin'}
				allowGroups={($user?.permissions?.access_grants?.allow_groups ?? true) ||
					$user?.role === 'admin'}
			/>
		</div>

		<div class="flex justify-end items-center {modal ? 'pt-4 gap-2 border-t border-slate-200 dark:border-slate-800 mt-4' : 'mt-4 gap-2'}">
			{#if modal}
				<button
					class="px-3.5 py-1.5 text-xs font-medium text-slate-600 hover:text-slate-800 dark:text-slate-400 dark:hover:text-slate-200 transition cursor-pointer"
					type="button"
					on:click={() => {
						onBack();
					}}
				>
					{$i18n.t('Cancel')}
				</button>
			{/if}

			<div>
				<button
					class="inline-flex items-center gap-2 px-4 py-2 text-xs font-semibold text-white bg-blue-600 hover:bg-blue-700 active:bg-blue-800 transition rounded-xl shadow-xs cursor-pointer {loading ? 'opacity-70 cursor-not-allowed' : ''}"
					type="submit"
					disabled={loading}
				>
					<span>{$i18n.t('Create Collection')}</span>

					{#if loading}
						<Spinner className="size-3.5" />
					{/if}
				</button>
			</div>
		</div>
	</form>
</div>

<script lang="ts">
	import dayjs from '$lib/dayjs';
	import duration from 'dayjs/plugin/duration';
	import relativeTime from 'dayjs/plugin/relativeTime';

	dayjs.extend(duration);
	dayjs.extend(relativeTime);

	import { getContext } from 'svelte';
	const i18n = getContext('i18n');

	import { capitalizeFirstLetter, formatFileSize } from '$lib/utils';
	import { WEBUI_BASE_URL } from '$lib/constants';

	import Tooltip from '$lib/components/common/Tooltip.svelte';
	import Dropdown from '$lib/components/common/Dropdown.svelte';
	import DropdownMenu from '$lib/components/common/DropdownMenu.svelte';
	import DocumentPage from '$lib/components/icons/DocumentPage.svelte';
	import EllipsisHorizontal from '$lib/components/icons/EllipsisHorizontal.svelte';
	import Download from '$lib/components/icons/Download.svelte';
	import GarbageBin from '$lib/components/icons/GarbageBin.svelte';
	import Pencil from '$lib/components/icons/Pencil.svelte';
	import Spinner from '$lib/components/common/Spinner.svelte';
	import DirectoryRow from './DirectoryRow.svelte';

	type KnowledgeFile = {
		id?: string;
		tempId?: string;
		itemId?: string;
		name?: string;
		status?: string;
		meta?: {
			name?: string;
			size?: number;
		};
		updated_at?: number;
		user?: {
			email?: string;
			name?: string;
		};
	};

	export let knowledge = null;
	export let selectedFileId = null;
	export let files: KnowledgeFile[] = [];
	export let directories = [];

	export let onClick: (fileId: string | undefined) => void = () => {};
	export let onDelete: (fileId: string | undefined) => void = () => {};
	export let onRename: (fileId: string, name: string) => void = () => {};
	export let onNavigateDirectory: (directoryId: string) => void = () => {};
	export let onRenameDirectory: (id: string, name: string) => void = () => {};
	export let onDeleteDirectory: (id: string) => void = () => {};
	export let onMoveFileToDirectory: (fileId: string, directoryId: string) => void = () => {};
	export let onMoveDirectoryToDirectory: (
		dirId: string,
		targetDirectoryId: string
	) => void = () => {};

	let editingFileId: string | null = null;
	let editName = '';
	let editInput: HTMLInputElement;

	const startRename = (file: KnowledgeFile) => {
		editingFileId = file?.id ?? file?.tempId;
		editName = file?.name ?? file?.meta?.name ?? '';
		setTimeout(() => editInput?.select(), 0);
	};

	const submitRename = () => {
		if (editingFileId && editName.trim()) {
			onRename(editingFileId, editName.trim());
		}
		editingFileId = null;
	};

	const cancelRename = () => {
		editingFileId = null;
	};
</script>

<div class=" max-h-full flex flex-col w-full gap-[0.03125rem]" role="list">
	<!-- Directories first -->
	{#each directories as dir (dir.id)}
		<DirectoryRow
			directory={dir}
			writeAccess={knowledge?.write_access}
			onNavigate={(id) => onNavigateDirectory(id)}
			onRename={(id, name) => onRenameDirectory(id, name)}
			onDelete={(id) => onDeleteDirectory(id)}
			onFileDrop={(fileId, directoryId) => onMoveFileToDirectory(fileId, directoryId)}
			onDirDrop={(dirId, targetId) => onMoveDirectoryToDirectory(dirId, targetId)}
		/>
	{/each}

	<!-- Files -->
	{#each files as file (file?.id ?? file?.itemId ?? file?.tempId)}
		{@const fileName = file?.name ?? file?.meta?.name ?? ''}
		{@const ext = fileName.includes('.') ? fileName.split('.').pop()?.toUpperCase() : 'DOC'}
		<div
			class="flex items-center w-full p-2.5 bg-white dark:bg-[#111827] hover:bg-slate-50 dark:hover:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-lg transition-colors gap-2.5 my-1 shadow-2xs group cursor-pointer {selectedFileId === (file?.id ?? file?.tempId) ? 'ring-1 ring-blue-500 border-blue-500' : ''}"
			role="listitem"
			draggable="true"
			on:dragstart={(e) => {
				const fileId = file?.id ?? file?.tempId;
				if (fileId) {
					e.dataTransfer?.setData('application/x-kb-file-move', JSON.stringify({ fileId }));
				}
			}}
		>
			<!-- Document Format Badge / Spinner -->
			<div class="flex items-center shrink-0">
				{#if file?.status !== 'uploading'}
					<div class="size-8 rounded-lg bg-blue-50 dark:bg-blue-950/40 text-blue-600 dark:text-blue-400 flex items-center justify-center font-bold text-[0.625rem] border border-blue-100 dark:border-blue-900/40">
						{ext.slice(0, 4)}
					</div>
				{:else}
					<div class="size-8 rounded-lg bg-blue-50 dark:bg-blue-950/40 flex items-center justify-center">
						<Spinner className="size-4 text-blue-600" />
					</div>
				{/if}
			</div>

			<button
				class="relative flex items-center gap-2 text-left flex-1 justify-between min-w-0"
				type="button"
				on:click={() => {
					if (editingFileId) return;
					onClick(file?.id ?? file?.tempId);
				}}
				on:dblclick={() => {
					if (knowledge?.write_access) startRename(file);
				}}
			>
				<div class="flex-1 min-w-0">
					{#if editingFileId === (file?.id ?? file?.tempId)}
						<!-- svelte-ignore a11y-autofocus -->
						<input
							bind:this={editInput}
							bind:value={editName}
							class="text-xs w-full bg-transparent border border-blue-500 rounded px-1.5 py-0.5 outline-hidden text-slate-900 dark:text-slate-100"
							on:keydown={(e) => {
								if (e.key === 'Enter') submitRename();
								if (e.key === 'Escape') cancelRename();
								if (e.key === ' ') e.stopPropagation();
							}}
							on:keyup={(e) => {
								if (e.key === ' ') e.stopPropagation();
							}}
							on:blur={submitRename}
							on:click={(e) => e.stopPropagation()}
							autofocus
						/>
					{:else}
						<div class="truncate text-xs font-semibold text-slate-800 dark:text-slate-200 group-hover:text-blue-600 dark:group-hover:text-blue-400 transition-colors">
							{fileName}
						</div>
						<div class="flex items-center gap-1.5 text-[0.6875rem] text-slate-500 dark:text-slate-400 mt-0.5">
							<span>{ext}</span>
							{#if file?.meta?.size}
								<span>·</span>
								<span>{formatFileSize(file?.meta?.size)}</span>
							{/if}
						</div>
					{/if}
				</div>

				<div class="flex items-center gap-2 shrink-0">
					{#if file?.updated_at}
						<Tooltip content={dayjs(file.updated_at * 1000).format('LLLL')}>
							<div class="text-[0.6875rem] text-slate-400 dark:text-slate-500">
								{dayjs(file.updated_at * 1000).fromNow()}
							</div>
						</Tooltip>
					{/if}

					{#if file?.user}
						<Tooltip
							content={file?.user?.email ?? $i18n.t('Deleted User')}
							className="hidden sm:flex shrink-0"
							placement="top-start"
						>
							<div class="shrink-0 text-[0.6875rem] text-slate-400 dark:text-slate-500">
								{$i18n.t('By {{name}}', {
									name: capitalizeFirstLetter(
										file?.user?.name ?? file?.user?.email ?? $i18n.t('Deleted User')
									)
								})}
							</div>
						</Tooltip>
					{/if}
				</div>
			</button>

			{#if knowledge?.write_access}
				<div class="flex items-center">
					<Dropdown align="end" sideOffset={4}>
						<button
							class="p-1 rounded-full hover:bg-gray-100 dark:hover:bg-gray-850 transition"
							type="button"
						>
							<EllipsisHorizontal className="size-3.5" />
						</button>

						<div slot="content">
							<DropdownMenu className="min-w-[8.75rem] z-[9999999]">
								<button
									type="button"
									class="select-none flex h-[1.6875rem] w-full cursor-pointer items-center gap-2 rounded-xl bg-transparent px-2 text-xs transition hover:text-gray-900 dark:hover:text-gray-100"
									on:click={() => {
										startRename(file);
									}}
								>
									<Pencil className="size-3.5" />
									{$i18n.t('Rename')}
								</button>
								<button
									type="button"
									class="select-none flex h-[1.6875rem] w-full cursor-pointer items-center gap-2 rounded-xl bg-transparent px-2 text-xs transition hover:text-gray-900 dark:hover:text-gray-100"
									on:click={() => {
										let fileId = file?.id ?? file?.tempId;
										window.open(`${WEBUI_BASE_URL}/api/v1/files/${fileId}/content`, '_blank');
									}}
								>
									<Download className="size-3.5" />
									{$i18n.t('Download')}
								</button>
								<button
									type="button"
									class="select-none flex h-[1.6875rem] w-full cursor-pointer items-center gap-2 rounded-xl bg-transparent px-2 text-xs transition hover:text-gray-900 dark:hover:text-gray-100"
									on:click={() => {
										onDelete(file?.id ?? file?.tempId);
									}}
								>
									<GarbageBin className="size-3.5" />
									{$i18n.t('Delete')}
								</button>
							</DropdownMenu>
						</div>
					</Dropdown>
				</div>
			{/if}
		</div>
	{/each}
</div>

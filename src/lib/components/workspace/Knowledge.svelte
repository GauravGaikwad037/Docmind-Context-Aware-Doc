<script lang="ts">
	import dayjs from 'dayjs';
	import relativeTime from 'dayjs/plugin/relativeTime';
	dayjs.extend(relativeTime);

	import { toast } from 'svelte-sonner';
	import { onMount, getContext, tick, onDestroy } from 'svelte';
	import type { Writable } from 'svelte/store';
	import type { i18n as i18nType } from 'i18next';

	const i18n = getContext<Writable<i18nType>>('i18n');

	import { WEBUI_NAME, user, workspaceActions, workspaceCounts } from '$lib/stores';
	import {
		deleteKnowledgeById,
		searchKnowledgeBases,
		exportKnowledgeById
	} from '$lib/apis/knowledge';

	import { goto } from '$app/navigation';
	import { capitalizeFirstLetter } from '$lib/utils';

	import DeleteConfirmDialog from '../common/ConfirmDialog.svelte';
	import ItemMenu from './Knowledge/ItemMenu.svelte';
	import CreateKnowledgeBase from './Knowledge/CreateKnowledgeBase.svelte';
	import Badge from '../common/Badge.svelte';
	import ChevronDown from '../icons/ChevronDown.svelte';
	import ChevronUp from '../icons/ChevronUp.svelte';
	import Modal from '../common/Modal.svelte';
	import Search from '../icons/Search.svelte';
	import Spinner from '../common/Spinner.svelte';
	import Tooltip from '../common/Tooltip.svelte';
	import XMark from '../icons/XMark.svelte';
	import ViewSelector from './common/ViewSelector.svelte';
	import TagSelector from './common/TagSelector.svelte';
	import Loader from '../common/Loader.svelte';

	type KnowledgeListItem = {
		id: string;
		name: string;
		description?: string;
		updated_at: number;
		file_count?: number;
		write_access?: boolean;
		meta?: any;
		user?: {
			name?: string;
			email?: string;
		};
	};

	export let showCreateOnMount = false;
	export let createModalCloseHref = '';

	let loaded = false;
	let showDeleteConfirm = false;
	let showCreateModal = false;
	let tagsContainerElement: HTMLDivElement;

	let selectedItem: KnowledgeListItem | null = null;

	let page = 1;
	let query = '';
	let searchDebounceTimer: ReturnType<typeof setTimeout>;
	let viewOption = '';
	let sourceOption = '';
	let sortKey = 'updated_at';
	let sortDirection = 'desc';

	let items: KnowledgeListItem[] | null = null;
	let total: number | null = null;

	let allItemsLoaded = false;
	let itemsLoading = false;

	$: if (loaded) {
		workspaceActions.set([
			{
				id: 'knowledge-new',
				label: $i18n.t('Create'),
				onClick: () => {
					showCreateModal = true;
				}
			}
		]);
	}

	const handleSearchInput = () => {
		clearTimeout(searchDebounceTimer);
		searchDebounceTimer = setTimeout(() => {
			init();
		}, 300);
	};

	onDestroy(() => {
		clearTimeout(searchDebounceTimer);
	});

	$: if (
		loaded &&
		viewOption !== undefined &&
		sourceOption !== undefined &&
		sortKey !== undefined &&
		sortDirection !== undefined
	) {
		init();
	}

	const setSortKey = (key: string) => {
		if (sortKey === key) {
			sortDirection = sortDirection === 'asc' ? 'desc' : 'asc';
		} else {
			sortKey = key;
			sortDirection = key === 'updated_at' ? 'desc' : 'asc';
		}
	};

	const reset = () => {
		page = 1;
		items = null;
		total = null;
		allItemsLoaded = false;
		itemsLoading = false;
	};

	const loadMoreItems = async () => {
		if (allItemsLoaded) return;
		page += 1;
		await getItemsPage();
	};

	const init = async () => {
		if (!loaded) return;

		reset();
		await getItemsPage();
	};

	const getItemsPage = async () => {
		itemsLoading = true;
		const res = await searchKnowledgeBases(
			localStorage.token,
			query,
			viewOption,
			page,
			sourceOption,
			sortKey,
			sortDirection
		).catch(() => {
			return [];
		});

		if (res) {
			console.log(res);
			total = res.total;
			workspaceCounts.update((counts) => ({ ...counts, knowledge: total }));
			const pageItems: KnowledgeListItem[] = res.items ?? [];

			if ((pageItems ?? []).length === 0) {
				allItemsLoaded = true;
			} else {
				allItemsLoaded = false;
			}

			if (items) {
				const existingIds = new Set(items.map((item) => item.id));
				const newItems = pageItems.filter((item) => !existingIds.has(item.id));
				items = [...items, ...newItems];
			} else {
				items = pageItems;
			}
		}

		itemsLoading = false;
		return res;
	};

	const deleteHandler = async (item: KnowledgeListItem | null) => {
		if (!item) return;

		const res = await deleteKnowledgeById(localStorage.token, item.id).catch((e) => {
			toast.error(`${e}`);
		});

		if (res) {
			toast.success($i18n.t('Knowledge deleted successfully.'));
			init();
		}
	};

	const closeCreateModal = async () => {
		showCreateModal = false;

		if (createModalCloseHref) {
			await goto(createModalCloseHref);
		}
	};

	const exportHandler = async (item: KnowledgeListItem) => {
		try {
			const blob = await exportKnowledgeById(localStorage.token, item.id);
			if (blob) {
				const url = URL.createObjectURL(blob);
				const a = document.createElement('a');
				a.href = url;
				a.download = `${item.name}.zip`;
				document.body.appendChild(a);
				a.click();
				document.body.removeChild(a);
				URL.revokeObjectURL(url);
				toast.success($i18n.t('Knowledge exported successfully'));
			}
		} catch (e) {
			toast.error(`${e}`);
		}
	};

	const openKnowledge = (item: KnowledgeListItem) => {
		if (item?.meta?.document) {
			toast.error(
				$i18n.t(
					'Only collections can be edited, create a new knowledge base to edit/add documents.'
				)
			);
			return;
		}

		goto(`/workspace/knowledge/${item.id}`);
	};

	const shouldIgnoreRowClick = (target: EventTarget | null) => {
		return target instanceof Element && !!target.closest('button, a, input, [role="menu"]');
	};

	const getKnowledgeMetaPreview = (item: KnowledgeListItem) => {
		const fileCount =
			item.file_count !== undefined
				? item.file_count === 1
					? $i18n.t('1 file')
					: $i18n.t('{{count}} files', { count: item.file_count })
				: null;

		if (!item?.meta) return [fileCount, item.description].filter(Boolean).join(' · ');

		if (item.meta.source === 'external') {
			return [
				fileCount,
				item.meta.external?.provider,
				item.meta.external?.source?.name,
				item.meta.external?.auth_mode,
				item.description
			]
				.filter(Boolean)
				.join(' · ');
		}

		const metadata = Object.entries(item.meta)
			.filter(([, value]) => value !== null && value !== undefined && value !== '')
			.map(([key, value]) => {
				if (typeof value === 'string' || typeof value === 'number' || typeof value === 'boolean') {
					return `${key}: ${value}`;
				}

				return key;
			})
			.join(' · ');

		return [fileCount, metadata, item.description].filter(Boolean).join(' · ');
	};

	onMount(async () => {
		viewOption = localStorage?.workspaceViewOption || '';
		sourceOption = localStorage?.workspaceKnowledgeSourceOption || '';
		loaded = true;
		await tick();

		if (items === null && !itemsLoading) {
			await init();
		}

		if (showCreateOnMount) {
			showCreateModal = true;
		}
	});
</script>

<svelte:head>
	<!-- LICENSE covers this Open WebUI browser-title identifier.
	Do not alter, remove, obscure, or replace it except as LICENSE permits:
	https://docs.openwebui.com/license. -->
	<title>
		{$i18n.t('Knowledge')} / {$WEBUI_NAME}
	</title>
</svelte:head>

{#if loaded}
	<DeleteConfirmDialog
		bind:show={showDeleteConfirm}
		on:confirm={() => {
			deleteHandler(selectedItem);
		}}
	/>

	<Modal bind:show={showCreateModal} size="md">
		<CreateKnowledgeBase
			modal={true}
			onBack={() => {
				closeCreateModal();
			}}
		/>
	</Modal>

	<div class="max-w-5xl mx-auto py-4 px-2 sm:px-4 space-y-4">
		<!-- DocMind Documents Header -->
		<div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-1">
			<div>
				<h1 class="text-2xl font-bold tracking-tight text-slate-900 dark:text-slate-100">
					{$i18n.t('Documents')}
				</h1>
				<p class="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
					{$i18n.t('Intelligent document repository and knowledge bases')}
				</p>
			</div>

			<div class="flex items-center gap-2">
				<button
					class="inline-flex items-center gap-2 px-3.5 py-2 rounded-md bg-blue-600 hover:bg-blue-700 active:bg-blue-800 text-white text-xs font-semibold shadow-xs transition-colors duration-150 cursor-pointer"
					on:click={() => {
						showCreateModal = true;
					}}
				>
					<svg class="size-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
						<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
					</svg>
					<span>{$i18n.t('Upload Documents')}</span>
				</button>
			</div>
		</div>

		<!-- Search & Filter Bar -->
		<div class="flex flex-col sm:flex-row items-stretch sm:items-center gap-2.5">
			<div class="flex flex-1 items-center bg-white dark:bg-[#111827] border border-slate-200 dark:border-slate-800 rounded-lg px-3 py-2 shadow-2xs focus-within:border-blue-500 focus-within:ring-1 focus-within:ring-blue-500 transition-all">
				<Search className="size-4 text-slate-400 dark:text-slate-500 shrink-0 mr-2.5" />
				<input
					class="w-full text-xs bg-transparent text-slate-900 dark:text-slate-100 outline-hidden placeholder:text-slate-400 dark:placeholder:text-slate-500"
					bind:value={query}
					on:input={handleSearchInput}
					aria-label={$i18n.t('Search documents...')}
					placeholder={$i18n.t('Search documents...')}
				/>
				{#if query}
					<button
						class="p-1 rounded-md text-slate-400 hover:text-slate-600 dark:hover:text-slate-200 transition"
						aria-label={$i18n.t('Clear search')}
						on:click={() => {
							query = '';
							handleSearchInput();
						}}
					>
						<XMark className="size-3.5" strokeWidth="2" />
					</button>
				{/if}
			</div>

			<div
				class="flex shrink-0 items-center gap-1.5 overflow-x-auto scrollbar-none"
				bind:this={tagsContainerElement}
				on:wheel={(e) => {
					if (e.deltaY !== 0) {
						e.preventDefault();
						e.currentTarget.scrollLeft += e.deltaY;
					}
				}}
			>
				<div class="flex items-center gap-1">
					<ViewSelector
						bind:value={viewOption}
						align="end"
						onChange={async (value) => {
							localStorage.workspaceViewOption = value;
							await tick();
						}}
					/>

					<TagSelector
						bind:value={sourceOption}
						align="end"
						placeholder={$i18n.t('All Sources')}
						items={[
							{ value: 'local', label: $i18n.t('Local') },
							{ value: 'external', label: $i18n.t('Connected') }
						]}
						onChange={async () => {
							localStorage.workspaceKnowledgeSourceOption = sourceOption;
							await tick();
						}}
					/>
				</div>
			</div>
		</div>

		<!-- Divider -->
		<div class="border-t border-slate-200 dark:border-slate-800"></div>

		{#if items !== null && total !== null}
			{#if (items ?? []).length !== 0}
				<div class="space-y-3">
					<div class="flex items-center justify-between text-xs font-semibold text-slate-700 dark:text-slate-300 px-1">
						<span>{$i18n.t('All Documents')} ({total})</span>
						<button
							class="inline-flex items-center gap-1 text-slate-400 hover:text-slate-600 dark:hover:text-slate-300 transition-colors cursor-pointer"
							type="button"
							on:click={() => setSortKey('updated_at')}
						>
							<span>{$i18n.t('Sort: {{key}}', { key: sortKey === 'updated_at' ? $i18n.t('Recent') : $i18n.t('Name') })}</span>
							{#if sortDirection === 'asc'}
								<ChevronUp className="size-3" />
							{:else}
								<ChevronDown className="size-3" />
							{/if}
						</button>
					</div>

					<div class="grid gap-2.5">
						{#each items as item}
							{@const metaPreview = getKnowledgeMetaPreview(item)}
							{@const ext = item.name.includes('.') ? item.name.split('.').pop()?.toUpperCase() : 'DOC'}
							<div
								class="group flex items-center justify-between gap-3 p-3 rounded-lg bg-white dark:bg-[#111827] border border-slate-200 dark:border-slate-800 hover:border-blue-500/60 dark:hover:border-blue-500/60 shadow-2xs transition-colors text-left cursor-pointer"
								role="button"
								tabindex="0"
								on:click={(e) => {
									if (shouldIgnoreRowClick(e.target)) return;
									openKnowledge(item);
								}}
								on:keydown={(e) => {
									if (e.currentTarget !== e.target) return;
									if (e.key === 'Enter' || e.key === ' ') {
										e.preventDefault();
										openKnowledge(item);
									}
								}}
							>
								<div class="flex min-w-0 flex-1 items-center gap-3">
									<!-- Document Format Icon / Badge -->
									<div class="size-10 rounded-lg bg-blue-50 dark:bg-blue-950/40 text-blue-600 dark:text-blue-400 flex flex-col items-center justify-center shrink-0 border border-blue-100 dark:border-blue-900/40">
										<span class="text-[0.6875rem] font-bold tracking-wider">{ext.slice(0, 4)}</span>
									</div>

									<div class="flex min-w-0 flex-1 flex-col">
										<div class="flex items-center gap-2">
											<div class="truncate text-sm font-semibold text-slate-800 dark:text-slate-100 group-hover:text-blue-600 dark:group-hover:text-blue-400 transition-colors">
												{item.name}
											</div>

											{#if item?.meta?.source === 'external'}
												<Badge
													type="muted"
													content={item?.meta?.external?.provider ?? $i18n.t('Connected')}
												/>
											{/if}

											{#if !item?.write_access && item?.meta?.source !== 'external'}
												<Badge type="muted" content={$i18n.t('Read Only')} />
											{/if}
										</div>

										<div class="flex items-center gap-2 mt-0.5 text-xs text-slate-500 dark:text-slate-400">
											{#if metaPreview}
												<span class="truncate">{metaPreview}</span>
												<span>·</span>
											{/if}
											<Tooltip content={dayjs(item.updated_at * 1000).format('LLLL')}>
												<span class="shrink-0">{dayjs(item.updated_at * 1000).fromNow()}</span>
											</Tooltip>
										</div>
									</div>
								</div>

								<div class="flex items-center gap-2 shrink-0">
									{#if item?.user}
										<div class="hidden sm:block text-xs text-slate-400 dark:text-slate-500">
											{$i18n.t('By {{name}}', {
												name: capitalizeFirstLetter(
													item?.user?.name ?? item?.user?.email ?? $i18n.t('Deleted User')
												)
											})}
										</div>
									{/if}

									{#if item?.write_access || $user?.role === 'admin'}
										<div class="shrink-0">
											<ItemMenu
												onExport={$user?.role === 'admin'
													? () => {
															exportHandler(item);
														}
													: null}
												on:delete={() => {
													selectedItem = item;
													showDeleteConfirm = true;
												}}
											/>
										</div>
									{/if}
								</div>
							</div>
						{/each}
					</div>
				</div>

				{#if !allItemsLoaded}
					<Loader
						on:visible={(e) => {
							if (!itemsLoading) {
								loadMoreItems();
							}
						}}
					>
						<div class="w-full flex justify-center py-4 text-xs animate-pulse items-center gap-2 text-slate-500">
							<Spinner className="size-4" />
							<div>{$i18n.t('Loading...')}</div>
						</div>
					</Loader>
				{/if}
			{:else}
				<div class="flex w-full flex-col items-center justify-center py-16 px-4 rounded-lg border border-dashed border-slate-200 dark:border-slate-800 bg-slate-50/50 dark:bg-slate-900/30">
					<div class="size-12 rounded-lg bg-blue-50 dark:bg-blue-950/40 text-blue-600 dark:text-blue-400 flex items-center justify-center mb-3 border border-blue-100 dark:border-blue-900/40">
						<svg class="size-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
							<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
						</svg>
					</div>
					<div class="text-sm font-semibold text-slate-800 dark:text-slate-200 mb-1">
						{$i18n.t('No documents found')}
					</div>
					<p class="text-xs text-slate-500 dark:text-slate-400 text-center max-w-sm mb-4">
						{$i18n.t('Upload documents or create a new collection to begin intelligent document search and understanding.')}
					</p>
					<button
						class="px-4 py-2 rounded-md bg-blue-600 hover:bg-blue-700 text-white text-xs font-semibold shadow-xs transition-colors cursor-pointer"
						on:click={() => {
							showCreateModal = true;
						}}
					>
						+ {$i18n.t('Upload Documents')}
					</button>
				</div>
			{/if}
		{:else}
			<div class="w-full h-full flex justify-center items-center py-12">
				<Spinner className="size-5 text-blue-600" />
			</div>
		{/if}
	</div>
{:else}
	<div class="w-full h-full flex justify-center items-center">
		<Spinner className="size-5" />
	</div>
{/if}

<script lang="ts">
	import { getContext } from 'svelte';
	import { embed, showControls, showEmbeds } from '$lib/stores';
	import { isValidHttpUrl } from '$lib/utils';

	import CitationModal from './Citations/CitationModal.svelte';
	import Document from '$lib/components/icons/Document.svelte';

	const i18n = getContext('i18n');

	export let id = '';
	export let chatId = '';

	export let sources = [];
	export let readOnly = false;

	let citations = [];
	let showPercentage = false;
	let showRelevance = true;

	let citationModal = null;

	let showCitations = true;
	let showCitationModal = false;

	let selectedCitation: any = null;

	export const showSourceModal = (sourceId) => {
		let index;
		let suffix = null;

		if (typeof sourceId === 'string') {
			const output = sourceId.split('#');
			index = parseInt(output[0]) - 1;

			if (output.length > 1) {
				suffix = output[1];
			}
		} else {
			index = sourceId - 1;
		}

		if (citations[index]) {
			console.log('Showing citation modal for:', citations[index]);

			if (citations[index]?.source?.embed_url) {
				const embedUrl = citations[index].source.embed_url;
				// The embed panel renders anything it cannot read as a URL as raw HTML
				if (
					typeof embedUrl === 'string' &&
					(isValidHttpUrl(embedUrl) || embedUrl.startsWith('//'))
				) {
					if (readOnly) {
						// Open in new tab if readOnly
						window.open(embedUrl, '_blank');
						return;
					} else {
						showControls.set(true);
						showEmbeds.set(true);
						embed.set({
							url: embedUrl,
							title: citations[index]?.source?.name || 'Embedded Content',
							source: citations[index],
							chatId: chatId,
							messageId: id,
							sourceId: sourceId
						});
					}
				} else {
					selectedCitation = citations[index];
					showCitationModal = true;
				}
			} else {
				selectedCitation = citations[index];
				showCitationModal = true;
			}
		}
	};

	function calculateShowRelevance(sources: any[]) {
		const distances = sources.flatMap((citation) => citation.distances ?? []);
		const inRange = distances.filter((d) => d !== undefined && d >= -1 && d <= 1).length;
		const outOfRange = distances.filter((d) => d !== undefined && (d < -1 || d > 1)).length;

		if (distances.length === 0) {
			return false;
		}

		// A single distance cannot be an outlier
		if (distances.length === 1) {
			return true;
		}

		if (
			(inRange === distances.length - 1 && outOfRange === 1) ||
			(outOfRange === distances.length - 1 && inRange === 1)
		) {
			return false;
		}

		return true;
	}

	function shouldShowPercentage(sources: any[]) {
		const distances = sources.flatMap((citation) => citation.distances ?? []);
		return distances.every((d) => d !== undefined && d >= -1 && d <= 1);
	}

	$: {
		citations = sources.reduce((acc, source) => {
			if (Object.keys(source).length === 0) {
				return acc;
			}

			source?.document?.forEach((document, index) => {
				const metadata = source?.metadata?.[index];
				const distance = source?.distances?.[index];

				// Within the same citation there could be multiple documents
				const id = metadata?.source ?? source?.source?.id ?? 'N/A';
				let _source = source?.source;

				if (metadata?.name) {
					_source = { ..._source, name: metadata.name };
				}

				if (id.startsWith('http://') || id.startsWith('https://')) {
					_source = { ..._source, name: id, url: id };
				}

				const existingSource = acc.find((item) => item.id === id);

				if (existingSource) {
					existingSource.document.push(document);
					existingSource.metadata.push(metadata);
					if (distance !== undefined) existingSource.distances.push(distance);
				} else {
					acc.push({
						id: id,
						source: _source,
						document: [document],
						metadata: metadata ? [metadata] : [],
						distances: distance !== undefined ? [distance] : []
					});
				}
			});

			return acc;
		}, []);
		console.log('citations', citations);

		showRelevance = calculateShowRelevance(citations);
		showPercentage = shouldShowPercentage(citations);
	}

	const decodeString = (str: string) => {
		try {
			return decodeURIComponent(str);
		} catch (e) {
			return str;
		}
	};
</script>

<CitationModal
	bind:show={showCitationModal}
	citation={selectedCitation}
	{showPercentage}
	{showRelevance}
/>

{#if citations.length > 0}
	<div class="mt-4 pt-3 border-t border-slate-200 dark:border-slate-800 w-full flex flex-col gap-2.5">
		<div class="flex items-center justify-between">
			<div class="flex items-center gap-2 text-xs font-semibold text-slate-700 dark:text-slate-300 tracking-tight">
				<Document className="size-3.5 text-blue-600 dark:text-blue-400 shrink-0" />
				<span>{$i18n.t('Sources & Grounded Evidence')}</span>
				<span class="text-[0.6875rem] font-normal text-slate-500 dark:text-slate-400">
					({citations.length === 1 ? $i18n.t('1 document') : $i18n.t('{{COUNT}} documents', { COUNT: citations.length })})
				</span>
			</div>
			<button
				class="text-[0.6875rem] font-medium text-slate-500 hover:text-blue-600 dark:text-slate-400 dark:hover:text-blue-400 cursor-pointer transition-colors"
				aria-expanded={showCitations}
				on:click={() => {
					showCitations = !showCitations;
				}}
			>
				{showCitations ? $i18n.t('Hide Evidence') : $i18n.t('Show Evidence')}
			</button>
		</div>

		{#if showCitations}
			<div class="grid grid-cols-1 sm:grid-cols-2 gap-2">
				{#each citations as citation, idx}
					<button
						id={`source-${id}-${idx + 1}`}
						aria-label={$i18n.t('View source: {{name}}', {
							name: decodeString(citation.source.name)
						})}
						class="text-left flex flex-col gap-1.5 p-3 rounded-lg bg-white dark:bg-[#111827] border border-slate-200 dark:border-slate-800 hover:border-blue-500/80 dark:hover:border-blue-500/80 shadow-2xs transition-all duration-150 cursor-pointer group"
						on:click={() => {
							showCitationModal = true;
							selectedCitation = citation;
						}}
					>
						<div class="flex items-center justify-between gap-2 w-full">
							<div class="flex items-center gap-2 min-w-0 flex-1">
								<span class="size-5 rounded-md bg-blue-50 dark:bg-blue-950/40 text-blue-600 dark:text-blue-400 text-[0.6875rem] font-bold flex items-center justify-center shrink-0 border border-blue-100 dark:border-blue-900/40">
									{idx + 1}
								</span>
								<span class="text-xs font-semibold text-slate-800 dark:text-slate-200 truncate group-hover:text-blue-600 dark:group-hover:text-blue-400 transition-colors">
									{decodeString(citation.source.name)}
								</span>
							</div>
							{#if citation?.metadata?.[0]?.page !== undefined}
								<span class="text-[0.625rem] font-medium px-1.5 py-0.5 rounded bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400 shrink-0">
									Page {citation.metadata[0].page + 1}
								</span>
							{/if}
						</div>

						{#if citation.document?.[0]}
							<div class="text-[0.6875rem] text-slate-600 dark:text-slate-400 line-clamp-2 italic border-l-2 border-slate-200 dark:border-slate-700 pl-2 mt-0.5 leading-relaxed">
								"{citation.document[0].trim()}"
							</div>
						{/if}
					</button>
				{/each}
			</div>
		{/if}
	</div>
{/if}

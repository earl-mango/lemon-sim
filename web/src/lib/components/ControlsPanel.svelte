<script lang="ts">
  import { Button } from '$lib/components/ui/button';
  import { Slider } from '$lib/components/ui/slider';
  import { Switch } from '$lib/components/ui/switch';
  import { Play, Pause, StepForward, RotateCcw } from 'lucide-svelte';

  interface Props {
    isPlaying: boolean;
    canStep: boolean;
    speedMs: number;
    scanMode: boolean;
    showPrefix: boolean;
    showTopN: boolean;
    onTogglePlay: () => void;
    onStep: () => void;
    onReset: () => void;
    onSpeedChange: (ms: number) => void;
    onScanToggle: (v: boolean) => void;
    onPrefixToggle: (v: boolean) => void;
    onTopNToggle: (v: boolean) => void;
  }

  let {
    isPlaying,
    canStep,
    speedMs,
    scanMode,
    showPrefix,
    showTopN,
    onTogglePlay,
    onStep,
    onReset,
    onSpeedChange,
    onScanToggle,
    onPrefixToggle,
    onTopNToggle,
  }: Props = $props();

  let speedValue = $state(0);
  $effect(() => {
    speedValue = speedMs;
  });
</script>

<div class="p-3 rounded-lg border bg-card space-y-4">
  <div class="flex items-center gap-2">
    <Button variant="outline" size="icon" onclick={onReset} title="Reset (R)">
      <RotateCcw class="h-4 w-4" />
    </Button>
    <Button variant="default" size="icon" onclick={onTogglePlay} title="Play/Pause (Space)" disabled={!canStep && !isPlaying}>
      {#if isPlaying}
        <Pause class="h-4 w-4" />
      {:else}
        <Play class="h-4 w-4" />
      {/if}
    </Button>
    <Button variant="outline" size="icon" onclick={onStep} title="Step (→)" disabled={!canStep}>
      <StepForward class="h-4 w-4" />
    </Button>
  </div>

  <div>
    <label class="text-xs text-muted-foreground block mb-1" for="speed">Speed: {speedMs}ms</label>
    <Slider
      id="speed"
      type="single"
      min={50}
      max={2000}
      step={50}
      value={speedValue}
      onValueChange={(v: number) => onSpeedChange(v)}
    />
  </div>

  <div class="space-y-2">
    <label class="flex items-center justify-between text-xs">
      <span>Scan mode (S)</span>
      <Switch checked={scanMode} onCheckedChange={onScanToggle} />
    </label>
    <label class="flex items-center justify-between text-xs">
      <span>Show prefix sum</span>
      <Switch checked={showPrefix} onCheckedChange={onPrefixToggle} />
    </label>
    <label class="flex items-center justify-between text-xs">
      <span>Show top-N</span>
      <Switch checked={showTopN} onCheckedChange={onTopNToggle} />
    </label>
  </div>
</div>

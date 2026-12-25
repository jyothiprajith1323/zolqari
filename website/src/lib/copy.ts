/**
 * Copy text to the clipboard. When the Clipboard API is missing or refused, select the
 * visible source element so the visitor can copy it by hand. Returns which path ran.
 */
export async function copyOrSelect(text: string, source: Element): Promise<'copied' | 'selected'> {
  try {
    if (!navigator.clipboard?.writeText) throw new Error('Clipboard API unavailable');
    await navigator.clipboard.writeText(text);
    return 'copied';
  } catch {
    const selection = window.getSelection();
    const range = document.createRange();
    range.selectNodeContents(source);
    selection?.removeAllRanges();
    selection?.addRange(range);
    return 'selected';
  }
}

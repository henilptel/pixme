export interface PixelSpriteActionEventDetail {
  /** The action's name in sprite.json. */
  action: string;
}

export interface PixelSpriteEventMap extends HTMLElementEventMap {
  actionstart: CustomEvent<PixelSpriteActionEventDetail>;
  actionend: CustomEvent<PixelSpriteActionEventDetail>;
}

/**
 * `<pixel-sprite src="sprite.json" action="idle" scale="4" autoplay>`: plays a pixme sprite (sprite.json v1).
 * Attributes: `src`, `action`, `scale`, `crop="visible"`, `idle`, `autoplay`, `idle-levels`, `aria-label`.
 */
export class PixelSprite extends HTMLElement {
  /** Resolves when the manifest is loaded and the first frame is drawn; rejects if the load fails. */
  readonly ready: Promise<void>;
  /** The action names in the manifest; empty until `ready`. */
  readonly actions: string[];
  /**
   * Plays an action after its frames are loaded. Resolves when a one-shot ends (or another play cuts it off),
   * or when a loop starts. Rejects for an unknown name.
   */
  play(name: string): Promise<void>;

  addEventListener<K extends keyof PixelSpriteEventMap>(
    type: K,
    listener: (this: PixelSprite, ev: PixelSpriteEventMap[K]) => unknown,
    options?: boolean | AddEventListenerOptions,
  ): void;
  addEventListener(
    type: string,
    listener: EventListenerOrEventListenerObject,
    options?: boolean | AddEventListenerOptions,
  ): void;
  removeEventListener<K extends keyof PixelSpriteEventMap>(
    type: K,
    listener: (this: PixelSprite, ev: PixelSpriteEventMap[K]) => unknown,
    options?: boolean | EventListenerOptions,
  ): void;
  removeEventListener(
    type: string,
    listener: EventListenerOrEventListenerObject,
    options?: boolean | EventListenerOptions,
  ): void;
}

declare global {
  interface HTMLElementTagNameMap {
    'pixel-sprite': PixelSprite;
  }
}

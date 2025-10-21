#!/usr/bin/env python3
"""
Enhanced Creative Glitch Effect Generator
Applies various digital glitch effects to images for artistic purposes
"""

from PIL import Image
import numpy as np
import random
import os
from pathlib import Path


class GlitchArtist:
    """Creative glitch effect generator with multiple artistic effects"""

    def __init__(self, intensity='medium'):
        """
        Initialize the glitch artist

        Args:
            intensity: 'low', 'medium', 'high', or 'extreme'
        """
        self.intensity_levels = {
            'low': 0.3,
            'medium': 0.6,
            'high': 0.8,
            'extreme': 1.0
        }
        self.intensity = self.intensity_levels.get(intensity, 0.6)

    def block_shift_glitch(self, pixels):
        """Horizontal block displacement - creates shifted rectangular regions"""
        if random.random() > (1 - self.intensity * 0.7):
            num_blocks = random.randint(1, int(5 * self.intensity) + 1)
            for _ in range(num_blocks):
                y = random.randint(0, max(0, pixels.shape[0] - 100))
                h = random.randint(10, int(150 * self.intensity))
                shift = random.randint(-int(50 * self.intensity), int(50 * self.intensity))

                if y + h < pixels.shape[0]:
                    block = pixels[y:y+h, :].copy()
                    pixels[y:y+h, :] = np.roll(block, shift, axis=1)
        return pixels

    def rgb_channel_separation(self, pixels):
        """RGB channel offset - chromatic aberration effect"""
        if random.random() > (1 - self.intensity * 0.8):
            num_separations = random.randint(1, 3)
            for _ in range(num_separations):
                channel = random.randint(0, 2)
                offset_x = random.randint(-int(15 * self.intensity), int(15 * self.intensity))
                offset_y = random.randint(-int(5 * self.intensity), int(5 * self.intensity))

                pixels[:, :, channel] = np.roll(pixels[:, :, channel], offset_x, axis=1)
                if offset_y != 0:
                    pixels[:, :, channel] = np.roll(pixels[:, :, channel], offset_y, axis=0)
        return pixels

    def scanline_distortion(self, pixels):
        """VHS-style horizontal line distortion"""
        if random.random() > (1 - self.intensity * 0.6):
            num_scans = random.randint(3, int(15 * self.intensity))
            for _ in range(num_scans):
                y = random.randint(0, pixels.shape[0] - 1)
                thickness = random.randint(1, int(5 * self.intensity) + 1)
                shift = random.randint(-int(30 * self.intensity), int(30 * self.intensity))

                if y + thickness < pixels.shape[0]:
                    line = pixels[y:y+thickness, :].copy()
                    pixels[y:y+thickness, :] = np.roll(line, shift, axis=1)
        return pixels

    def pixelation_blocks(self, pixels):
        """Random pixelated/mosaic regions"""
        if random.random() > (1 - self.intensity * 0.5):
            num_blocks = random.randint(2, int(10 * self.intensity))
            for _ in range(num_blocks):
                x = random.randint(0, max(0, pixels.shape[1] - 100))
                y = random.randint(0, max(0, pixels.shape[0] - 100))
                w = random.randint(30, int(150 * self.intensity))
                h = random.randint(30, int(150 * self.intensity))
                pixel_size = random.randint(5, int(20 * self.intensity))

                if x + w < pixels.shape[1] and y + h < pixels.shape[0]:
                    region = pixels[y:y+h, x:x+w].copy()
                    # Downscale then upscale for pixelation
                    small_h = max(1, h // pixel_size)
                    small_w = max(1, w // pixel_size)
                    temp_img = Image.fromarray(region.astype('uint8'))
                    temp_img = temp_img.resize((small_w, small_h), Image.NEAREST)
                    temp_img = temp_img.resize((w, h), Image.NEAREST)
                    pixels[y:y+h, x:x+w] = np.array(temp_img)
        return pixels

    def digital_artifacts(self, pixels):
        """Compression-like digital artifacts and noise blocks"""
        num_artifacts = random.randint(int(5 * self.intensity), int(20 * self.intensity))
        for _ in range(num_artifacts):
            x = random.randint(0, max(0, pixels.shape[1] - 80))
            y = random.randint(0, max(0, pixels.shape[0] - 80))
            w = random.randint(5, int(60 * self.intensity))
            h = random.randint(5, int(60 * self.intensity))

            if x + w < pixels.shape[1] and y + h < pixels.shape[0]:
                artifact_type = random.choice(['noise', 'solid', 'invert', 'corrupt'])

                if artifact_type == 'noise':
                    pixels[y:y+h, x:x+w] = np.random.randint(0, 256, (h, w, 3))
                elif artifact_type == 'solid':
                    color = [random.randint(0, 255) for _ in range(3)]
                    pixels[y:y+h, x:x+w] = color
                elif artifact_type == 'invert':
                    pixels[y:y+h, x:x+w] = 255 - pixels[y:y+h, x:x+w]
                elif artifact_type == 'corrupt':
                    pixels[y:y+h, x:x+w] = pixels[y:y+h, x:x+w] ^ random.randint(0, 255)
        return pixels

    def color_corruption(self, pixels):
        """Channel swapping and color corruption"""
        if random.random() > (1 - self.intensity * 0.5):
            num_corruptions = random.randint(1, int(3 * self.intensity) + 1)
            for _ in range(num_corruptions):
                x = random.randint(0, max(0, pixels.shape[1] - 150))
                y = random.randint(0, max(0, pixels.shape[0] - 150))
                w = random.randint(50, int(300 * self.intensity))
                h = random.randint(50, int(300 * self.intensity))

                if x + w < pixels.shape[1] and y + h < pixels.shape[0]:
                    region = pixels[y:y+h, x:x+w].copy()
                    # Randomly shuffle channels
                    channels = [0, 1, 2]
                    random.shuffle(channels)
                    pixels[y:y+h, x:x+w] = region[:, :, channels]
        return pixels

    def vertical_glitch(self, pixels):
        """Vertical displacement glitches"""
        if random.random() > (1 - self.intensity * 0.4):
            num_glitches = random.randint(1, int(5 * self.intensity))
            for _ in range(num_glitches):
                x = random.randint(0, pixels.shape[1] - 1)
                width = random.randint(5, int(50 * self.intensity))
                shift = random.randint(-int(30 * self.intensity), int(30 * self.intensity))

                if x + width < pixels.shape[1]:
                    column = pixels[:, x:x+width].copy()
                    pixels[:, x:x+width] = np.roll(column, shift, axis=0)
        return pixels

    def static_noise(self, pixels):
        """TV static effect overlay"""
        if random.random() > (1 - self.intensity * 0.3):
            noise_intensity = random.uniform(0.1, 0.4 * self.intensity)
            noise = np.random.randint(-int(50 * noise_intensity),
                                     int(50 * noise_intensity),
                                     pixels.shape, dtype=np.int16)
            pixels = np.clip(pixels.astype(np.int16) + noise, 0, 255).astype(np.uint8)
        return pixels

    def wave_distortion(self, pixels):
        """Sine wave-based distortion"""
        if random.random() > (1 - self.intensity * 0.5):
            amplitude = random.randint(5, int(30 * self.intensity))
            frequency = random.uniform(0.01, 0.05)
            direction = random.choice(['horizontal', 'vertical'])

            result = np.zeros_like(pixels)

            if direction == 'horizontal':
                for y in range(pixels.shape[0]):
                    shift = int(amplitude * np.sin(2 * np.pi * frequency * y))
                    result[y, :] = np.roll(pixels[y, :], shift, axis=0)
            else:
                for x in range(pixels.shape[1]):
                    shift = int(amplitude * np.sin(2 * np.pi * frequency * x))
                    result[:, x] = np.roll(pixels[:, x], shift, axis=0)

            pixels = result
        return pixels

    def apply_glitch(self, image_path, output_path, seed=None):
        """
        Apply creative glitch effects to an image

        Args:
            image_path: Path to input image
            output_path: Path to save glitched image
            seed: Optional random seed for reproducibility
        """
        if seed is not None:
            random.seed(seed)
            np.random.seed(seed)

        img = Image.open(image_path)
        pixels = np.array(img)

        # Apply effects in random order for more creative results
        effects = [
            self.wave_distortion,
            self.block_shift_glitch,
            self.scanline_distortion,
            self.rgb_channel_separation,
            self.vertical_glitch,
            self.pixelation_blocks,
            self.color_corruption,
            self.digital_artifacts,
            self.static_noise,
        ]

        random.shuffle(effects)

        for effect in effects:
            pixels = effect(pixels)

        result = Image.fromarray(pixels.astype('uint8'))
        result.save(output_path)
        print(f"Glitched image saved to: {output_path}")

    def create_variations(self, image_path, output_dir, num_variations=5):
        """
        Create multiple glitched variations of an image

        Args:
            image_path: Path to input image
            output_dir: Directory to save variations
            num_variations: Number of variations to create
        """
        Path(output_dir).mkdir(parents=True, exist_ok=True)

        for i in range(num_variations):
            output_path = os.path.join(output_dir, f'glitch_variation_{i+1:02d}.png')
            self.apply_glitch(image_path, output_path, seed=None)

        print(f"Created {num_variations} variations in: {output_dir}")

    def create_animation_frames(self, image_path, output_dir, num_frames=60):
        """
        Create frames for a glitch animation

        Args:
            image_path: Path to input image
            output_dir: Directory to save frames
            num_frames: Number of frames to generate
        """
        Path(output_dir).mkdir(parents=True, exist_ok=True)

        for frame in range(num_frames):
            output_path = os.path.join(output_dir, f'frame_{frame:03d}.png')
            self.apply_glitch(image_path, output_path, seed=None)

        print(f"Created {num_frames} animation frames in: {output_dir}")


def main():
    """Main function to demonstrate glitch effects"""

    # Find the image in the repo
    image_path = 'IMG_5788.jpg'

    if not os.path.exists(image_path):
        print(f"Error: {image_path} not found!")
        return

    print("=" * 60)
    print("Creative Glitch Effect Generator")
    print("=" * 60)

    # Create different intensity levels
    intensities = ['low', 'medium', 'high', 'extreme']

    for intensity in intensities:
        print(f"\nGenerating {intensity} intensity glitch...")
        artist = GlitchArtist(intensity=intensity)
        output_path = f'glitched_{intensity}.png'
        artist.apply_glitch(image_path, output_path)

    # Create variations
    print("\nGenerating creative variations...")
    artist = GlitchArtist(intensity='high')
    artist.create_variations(image_path, 'glitch_variations', num_variations=10)

    # Create animation frames
    print("\nGenerating animation frames...")
    artist = GlitchArtist(intensity='medium')
    artist.create_animation_frames(image_path, 'animation_frames', num_frames=30)

    print("\n" + "=" * 60)
    print("Glitch generation complete!")
    print("=" * 60)
    print("\nGenerated files:")
    print("  - glitched_low.png")
    print("  - glitched_medium.png")
    print("  - glitched_high.png")
    print("  - glitched_extreme.png")
    print("  - glitch_variations/ (10 unique variations)")
    print("  - animation_frames/ (30 frames)")


if __name__ == '__main__':
    main()

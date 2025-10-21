#!/usr/bin/env python3
"""
Pixelator Effect Generator - Creates artistic mosaic/pixelation effects
Based on the reference style from pixerlator.jpg
"""

from PIL import Image, ImageDraw
import numpy as np
import random
import os
from pathlib import Path


class Pixelator:
    """Creates artistic pixelation and mosaic effects with grid-based blocks"""

    def __init__(self, style='medium'):
        """
        Initialize the pixelator

        Args:
            style: 'subtle', 'medium', 'heavy', or 'extreme'
        """
        self.style_configs = {
            'subtle': {
                'min_block': 40,
                'max_block': 100,
                'displacement_prob': 0.15,
                'max_displacement': 15,
                'grid_opacity': 0.2,
                'color_variation': 0.03
            },
            'medium': {
                'min_block': 60,
                'max_block': 150,
                'displacement_prob': 0.25,
                'max_displacement': 30,
                'grid_opacity': 0.3,
                'color_variation': 0.05
            },
            'heavy': {
                'min_block': 80,
                'max_block': 200,
                'displacement_prob': 0.30,
                'max_displacement': 50,
                'grid_opacity': 0.4,
                'color_variation': 0.08
            },
            'extreme': {
                'min_block': 100,
                'max_block': 300,
                'displacement_prob': 0.35,
                'max_displacement': 80,
                'grid_opacity': 0.5,
                'color_variation': 0.1
            }
        }
        self.config = self.style_configs.get(style, self.style_configs['medium'])

    def create_adaptive_grid(self, width, height):
        """
        Create a grid with varying block sizes for organic mosaic effect
        Uses a more organic approach with larger varied blocks

        Returns:
            List of (x, y, w, h) tuples representing blocks
        """
        blocks = []

        # Create a grid with larger base divisions
        grid_size = self.config['min_block']
        grid_h = (height + grid_size - 1) // grid_size
        grid_w = (width + grid_size - 1) // grid_size

        # Track which grid cells are filled
        filled = np.zeros((grid_h, grid_w), dtype=bool)

        # Place blocks starting from random positions
        attempts = 0
        max_attempts = grid_h * grid_w * 2

        while not np.all(filled) and attempts < max_attempts:
            # Find unfilled cells
            unfilled = np.argwhere(~filled)
            if len(unfilled) == 0:
                break

            # Pick random unfilled cell
            gy, gx = unfilled[random.randint(0, len(unfilled) - 1)]

            # Determine block size in grid units (larger blocks)
            max_block_grid = self.config['max_block'] // grid_size
            min_block_grid = max(1, self.config['min_block'] // grid_size)

            bw = random.randint(min_block_grid, max_block_grid)
            bh = random.randint(min_block_grid, max_block_grid)

            # Clip to grid bounds
            bw = min(bw, grid_w - gx)
            bh = min(bh, grid_h - gy)

            # Check if this area is available
            if not filled[gy:gy+bh, gx:gx+bw].any():
                # Mark as filled
                filled[gy:gy+bh, gx:gx+bw] = True

                # Convert to pixel coordinates
                px = gx * grid_size
                py = gy * grid_size
                pw = min(bw * grid_size, width - px)
                ph = min(bh * grid_size, height - py)

                blocks.append((px, py, pw, ph))

            attempts += 1

        # Fill remaining gaps
        for gy in range(grid_h):
            for gx in range(grid_w):
                if not filled[gy, gx]:
                    px = gx * grid_size
                    py = gy * grid_size
                    pw = min(grid_size, width - px)
                    ph = min(grid_size, height - py)
                    blocks.append((px, py, pw, ph))
                    filled[gy, gx] = True

        return blocks

    def average_color_in_block(self, pixels, x, y, w, h):
        """Calculate average color in a block region"""
        if x + w > pixels.shape[1]:
            w = pixels.shape[1] - x
        if y + h > pixels.shape[0]:
            h = pixels.shape[0] - y

        block = pixels[y:y+h, x:x+w]
        avg_color = np.mean(block, axis=(0, 1)).astype(np.uint8)

        # Add slight color variation for artistic effect
        variation = int(self.config['color_variation'] * 255)
        if variation > 0:
            noise = np.random.randint(-variation, variation, 3)
            avg_color = np.clip(avg_color.astype(np.int16) + noise, 0, 255).astype(np.uint8)

        return tuple(avg_color)

    def apply_displacement(self, blocks):
        """
        Randomly displace some blocks for glitch effect

        Args:
            blocks: List of (x, y, w, h) tuples

        Returns:
            List of (x, y, w, h, dx, dy) tuples with displacement offsets
        """
        displaced_blocks = []

        for x, y, w, h in blocks:
            dx, dy = 0, 0

            if random.random() < self.config['displacement_prob']:
                dx = random.randint(-self.config['max_displacement'],
                                   self.config['max_displacement'])
                dy = random.randint(-self.config['max_displacement'] // 2,
                                   self.config['max_displacement'] // 2)

            displaced_blocks.append((x, y, w, h, dx, dy))

        return displaced_blocks

    def draw_grid_lines(self, draw, blocks, width, height):
        """Draw visible grid lines on the image"""
        grid_color = (255, 255, 255)  # White grid lines
        alpha = int(self.config['grid_opacity'] * 255)

        # Draw vertical and horizontal lines
        drawn_x = set()
        drawn_y = set()

        for x, y, w, h, *_ in blocks:
            # Vertical lines
            if x not in drawn_x and x > 0:
                draw.line([(x, 0), (x, height)], fill=grid_color, width=1)
                drawn_x.add(x)

            # Horizontal lines
            if y not in drawn_y and y > 0:
                draw.line([(0, y), (width, y)], fill=grid_color, width=1)
                drawn_y.add(y)

    def create_mosaic_effect(self, image_path, output_path, seed=None):
        """
        Apply pixelator mosaic effect to an image

        Args:
            image_path: Path to input image
            output_path: Path to save pixelated image
            seed: Optional random seed for reproducibility
        """
        if seed is not None:
            random.seed(seed)
            np.random.seed(seed)

        # Load image
        img = Image.open(image_path)
        pixels = np.array(img)
        height, width = pixels.shape[:2]

        # Create result image
        result = Image.new('RGB', (width, height))
        draw = ImageDraw.Draw(result)

        # Generate adaptive grid
        blocks = self.create_adaptive_grid(width, height)

        # Apply displacement
        displaced_blocks = self.apply_displacement(blocks)

        # Fill blocks with average colors
        for x, y, w, h, dx, dy in displaced_blocks:
            # Calculate average color from original position
            avg_color = self.average_color_in_block(pixels, x, y, w, h)

            # Draw block at displaced position
            draw_x = x + dx
            draw_y = y + dy

            # Ensure drawing stays within bounds
            draw_x = max(0, min(draw_x, width - w))
            draw_y = max(0, min(draw_y, height - h))

            # Draw filled rectangle
            draw.rectangle([draw_x, draw_y, draw_x + w - 1, draw_y + h - 1],
                         fill=avg_color, outline=None)

        # Draw grid lines
        self.draw_grid_lines(draw, displaced_blocks, width, height)

        # Save result
        result.save(output_path)
        print(f"Pixelated image saved to: {output_path}")

    def create_variations(self, image_path, output_dir, num_variations=5):
        """
        Create multiple pixelated variations

        Args:
            image_path: Path to input image
            output_dir: Directory to save variations
            num_variations: Number of variations to create
        """
        Path(output_dir).mkdir(parents=True, exist_ok=True)

        for i in range(num_variations):
            output_path = os.path.join(output_dir, f'pixelated_variation_{i+1:02d}.png')
            self.create_mosaic_effect(image_path, output_path, seed=None)

        print(f"Created {num_variations} variations in: {output_dir}")

    def create_animation_frames(self, image_path, output_dir, num_frames=30):
        """
        Create frames for a pixelation animation

        Args:
            image_path: Path to input image
            output_dir: Directory to save frames
            num_frames: Number of frames to generate
        """
        Path(output_dir).mkdir(parents=True, exist_ok=True)

        for frame in range(num_frames):
            output_path = os.path.join(output_dir, f'pixelated_frame_{frame:03d}.png')
            self.create_mosaic_effect(image_path, output_path, seed=None)

        print(f"Created {num_frames} animation frames in: {output_dir}")


def main():
    """Main function to demonstrate pixelator effects"""

    # Find the image in the repo
    image_path = 'IMG_5788.jpg'

    if not os.path.exists(image_path):
        print(f"Error: {image_path} not found!")
        return

    print("=" * 60)
    print("Pixelator Mosaic Effect Generator")
    print("Based on pixerlator.jpg reference style")
    print("=" * 60)

    # Create different style levels
    styles = ['subtle', 'medium', 'heavy', 'extreme']

    for style in styles:
        print(f"\nGenerating {style} style pixelation...")
        pixelator = Pixelator(style=style)
        output_path = f'pixelated_{style}.png'
        pixelator.create_mosaic_effect(image_path, output_path)

    # Create variations
    print("\nGenerating creative variations...")
    pixelator = Pixelator(style='heavy')
    pixelator.create_variations(image_path, 'pixelated_variations', num_variations=10)

    # Create animation frames
    print("\nGenerating animation frames...")
    pixelator = Pixelator(style='medium')
    pixelator.create_animation_frames(image_path, 'pixelated_frames', num_frames=30)

    print("\n" + "=" * 60)
    print("Pixelation complete!")
    print("=" * 60)
    print("\nGenerated files:")
    print("  - pixelated_subtle.png")
    print("  - pixelated_medium.png")
    print("  - pixelated_heavy.png")
    print("  - pixelated_extreme.png")
    print("  - pixelated_variations/ (10 unique variations)")
    print("  - pixelated_frames/ (30 frames)")


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""
Generate placeholder icons for the Chrome extension.

This creates simple colored square icons using Pillow.
You can replace these with proper designed icons later.

Usage:
    pip install Pillow
    python scripts/generate_icons.py
"""

try:
    from PIL import Image, ImageDraw
except ImportError:
    print("Pillow not installed. Install with: pip install Pillow")
    print("\nAlternatively, manually create PNG icons at these sizes:")
    print("  - extension/icons/icon16.png (16x16)")
    print("  - extension/icons/icon48.png (48x48)")
    print("  - extension/icons/icon128.png (128x128)")
    exit(1)

import os
from pathlib import Path


def create_gradient_circle(size: int) -> Image.Image:
    """Create a circular icon with gradient."""
    # Create image with transparency
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Colors (indigo to purple gradient approximation)
    center = size // 2
    radius = size // 2 - 2

    # Draw filled circle with gradient-like effect
    for r in range(radius, 0, -1):
        # Interpolate color from outer (indigo) to inner (purple)
        t = r / radius
        red = int(99 + (168 - 99) * (1 - t))
        green = int(102 + (85 - 102) * (1 - t))
        blue = int(241 + (247 - 241) * (1 - t))

        draw.ellipse(
            [center - r, center - r, center + r, center + r],
            fill=(red, green, blue, 255)
        )

    # Draw simple network nodes
    node_color = (255, 255, 255, 200)
    node_radius = max(1, size // 16)
    line_width = max(1, size // 32)

    # Node positions (relative to center)
    nodes = [
        (0, 0),  # Center
        (-0.3, -0.3),  # Top-left
        (0.3, -0.25),  # Top-right
        (-0.25, 0.35),  # Bottom-left
        (0.35, 0.3),  # Bottom-right
    ]

    # Convert to absolute positions
    node_positions = [
        (int(center + n[0] * radius * 0.7), int(center + n[1] * radius * 0.7))
        for n in nodes
    ]

    # Draw connections (lines)
    line_color = (255, 255, 255, 150)
    for i, pos1 in enumerate(node_positions):
        for pos2 in node_positions[i+1:]:
            draw.line([pos1, pos2], fill=line_color, width=line_width)

    # Draw nodes
    for pos in node_positions:
        draw.ellipse(
            [pos[0] - node_radius, pos[1] - node_radius,
             pos[0] + node_radius, pos[1] + node_radius],
            fill=node_color
        )

    return img


def main():
    # Determine paths
    script_dir = Path(__file__).parent
    project_root = script_dir.parent
    icons_dir = project_root / "extension" / "icons"

    # Create icons directory if needed
    icons_dir.mkdir(parents=True, exist_ok=True)

    # Generate icons at different sizes
    sizes = [16, 48, 128]

    for size in sizes:
        icon = create_gradient_circle(size)
        output_path = icons_dir / f"icon{size}.png"
        icon.save(output_path, "PNG")
        print(f"Created: {output_path}")

    print("\nIcons generated successfully!")
    print("You can now load the extension in Chrome.")


if __name__ == "__main__":
    main()

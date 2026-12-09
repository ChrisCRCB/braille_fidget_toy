import math
from dataclasses import dataclass

import cadquery as cq


def inradius_from_side_length(sides: int, length: float) -> float:
    """Return the inradius from the number of `sides`, and the `length` of each side."""
    return length / (2 * math.tan(math.pi / sides))


@dataclass(frozen=True)
class BrailleFidgetToy:
    """A braille fidget toy.

    This toy is made up of `number_of_parts` octagonal pieces, with braille dots on their faces.

    Each part will fit into the next by way of a disk on a short shaft which will fit into a corresponding hole.
    """

    number_of_parts: int = 12
    """The number of parts to model."""

    dot_size: float = 2
    """The diameter of the spheres that will make up the braille dots."""

    dot_spacing: float = 1
    """The amount of space to add between the dots."""

    @property
    def face_length(self) -> float:
        """The length of each face."""
        return (self.dot_size + self.dot_spacing) * 3

    def get_part(self) -> cq.Workplane:
        """Model a single part."""
        sides = 8
        apothem = inradius_from_side_length(sides, self.face_length)
        diameter = 2 * apothem / math.cos(math.pi / sides)
        print(diameter)
        dot_radius = self.dot_size / 2
        octagon = (
            cq.Workplane("XY").polygon(sides, diameter).extrude(dot_radius, both=True)
        )
        dots: list[tuple[bool, bool, bool]] = [
            (True, False, False),
            (True, True, False),
            (True, True, True),
            (False, True, True),
            (False, False, False),
            (False, False, True),
            (False, True, False),
            (True, False, True),
        ]
        dot = cq.Workplane("XY").sphere(dot_radius)
        for dot1, dot2, dot3 in dots:
            if dot1:
                octagon = octagon.union(
                    dot.translate((apothem, self.dot_size + self.dot_spacing, 0))
                )
            if dot2:
                octagon = octagon.union(dot.translate((apothem, 0, 0)))
            if dot3:
                octagon = octagon.union(
                    dot.translate((apothem, -self.dot_size - self.dot_spacing, 0))
                )
            octagon = octagon.rotate((0, 0, 0), (1, 0, 0), 45)
        return octagon.rotate((0, 0, 0), (0, 1, 0), 90)


if __name__ == "__main__":
    toy = BrailleFidgetToy()
    part = toy.get_part()
    part.export("part.step")

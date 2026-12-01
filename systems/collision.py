from pygame import Rect, Vector2 as V

from game.settings import ARENA, ENEMY_RADIUS, PLAYER_RADIUS


def unit(v):
    return v.normalize() if v.length_squared() else V()


def move(pos, delta, radius, walls):
    # Resolve each axis independently to allow sliding along walls.
    for axis in (0, 1):
        candidate = V(pos)
        candidate[axis] += delta[axis]
        candidate.x = max(ARENA.left+radius, min(ARENA.right-radius, candidate.x))
        candidate.y = max(ARENA.top+radius, min(ARENA.bottom-radius, candidate.y))
        box = Rect(0, 0, radius*2, radius*2)
        box.center = candidate
        if not any(box.colliderect(w) for w in walls):
            pos = candidate
    return pos


def clear_path(a, b, walls):
    return not any(w.clipline(a, b) for w in walls)


def first_wall_impact(origin, end, walls):
    """Squared distance along this segment to the nearest wall, or infinity."""
    return min(
        (origin.distance_squared_to(hit[0]) for wall in walls
         if (hit := wall.clipline(origin, end))),
        default=float('inf'),
    )


def pursuit_direction(pos, target, walls):
    if clear_path(pos, target, walls):
        return unit(target-pos)
    # Look for a corner the enemy can round without its body clipping cover.
    clearance = [wall.inflate(30,30) for wall in walls]
    corners = (V(x,y) for wall in clearance
               for x in (wall.left-2, wall.right+2)
               for y in (wall.top-2, wall.bottom+2))
    waypoint = min(
        (corner for corner in corners if ARENA.inflate(-2*ENEMY_RADIUS,-2*ENEMY_RADIUS).collidepoint(corner)
         and clear_path(pos, corner, clearance) and clear_path(corner, target, clearance)),
        key=lambda corner: pos.distance_to(corner) + corner.distance_to(target),
        default=target,
    )
    return unit(waypoint-pos)


def trace(origin, direction, distance, walls):
    end = origin + direction*distance
    for wall in walls:
        clipped = wall.clipline(origin, end)
        if clipped:
            end = V(clipped[0])
    return end


def player_hitbox(pos):
    target = Rect(0,0,PLAYER_RADIUS*2,PLAYER_RADIUS*2)
    target.center = pos
    return target

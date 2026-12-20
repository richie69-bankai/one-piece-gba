#ifndef FMI_JUMP_NODES_H
#define FMI_JUMP_NODES_H

struct FmiJumpNode { int wx; int wy; };

constexpr FmiJumpNode FMI_Z1_JUMP_NODES[] = {
    { -236, 44 },
    { -4, 180 },
    { 236, -52 },
};
constexpr int FMI_Z1_JUMP_NODE_COUNT = 3;

constexpr FmiJumpNode FMI_Z2_JUMP_NODES[] = {
    { 28, -148 },
    { 212, 44 },
};
constexpr int FMI_Z2_JUMP_NODE_COUNT = 2;

constexpr FmiJumpNode FMI_Z3_JUMP_NODES[] = {
    { -228, 20 },
};
constexpr int FMI_Z3_JUMP_NODE_COUNT = 1;

constexpr FmiJumpNode FMI_Z4_JUMP_NODES[] = {
    { -84, 100 },
    { -44, 84 },
};
constexpr int FMI_Z4_JUMP_NODE_COUNT = 2;

constexpr FmiJumpNode FMI_Z5_JUMP_NODES[] = {
    { -208, -186 },
    { 232, -76 },
};
constexpr int FMI_Z5_JUMP_NODE_COUNT = 2;

constexpr FmiJumpNode FMI_Z6_JUMP_NODES[] = {
    { 34, -164 },
    { 232, 34 },
};
constexpr int FMI_Z6_JUMP_NODE_COUNT = 2;

#endif

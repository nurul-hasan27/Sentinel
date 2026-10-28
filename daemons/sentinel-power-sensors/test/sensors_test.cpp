#include "sensors.hpp"

#include <gtest/gtest.h>

using namespace sentinel;

TEST(PowerSensors, ReadingBecomesSensorAndCapValues)
{
    auto v = makeSensorValues(true, 812.5, 1000, 950);
    EXPECT_TRUE(v.functional);
    EXPECT_DOUBLE_EQ(v.valueW, 812.5);
    EXPECT_DOUBLE_EQ(v.maxW, 1500);
    EXPECT_EQ(v.capW, 950u);
    EXPECT_TRUE(v.capEnabled);
    EXPECT_EQ(v.capMaxW, 1000u);
    EXPECT_EQ(v.capMinW, 500u);
}

TEST(PowerSensors, NoCapIsTheInvalidValueAndDisabled)
{
    auto v = makeSensorValues(true, 600, 1000, -1);
    EXPECT_EQ(v.capW, kCapInvalid);
    EXPECT_FALSE(v.capEnabled);
}

TEST(PowerSensors, AFailedReadIsNotFunctional)
{
    auto v = makeSensorValues(false, 0, 0, -1);
    EXPECT_FALSE(v.functional);
    EXPECT_EQ(v.capW, kCapInvalid);
}

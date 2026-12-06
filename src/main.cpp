#include "bn_core.h"
#include "bn_backdrop.h"
#include "bn_color.h"
#include "bn_colors.h"
#include "bn_keypad.h"

int main()
{
    bn::core::init();

    // Start with Grand Line Ocean Blue (5-bit RGB: 0-31)
    bn::backdrop::set_color(bn::color(4, 16, 28));

    while(true)
    {
        if(bn::keypad::a_pressed())
        {
            bn::backdrop::set_color(bn::colors::red);     // Luffy Red
        }
        else if(bn::keypad::b_pressed())
        {
            bn::backdrop::set_color(bn::colors::green);   // Zoro Green
        }
        else if(bn::keypad::l_pressed())
        {
            bn::backdrop::set_color(bn::colors::orange);  // Nami Orange
        }
        else if(bn::keypad::r_pressed())
        {
            bn::backdrop::set_color(bn::colors::yellow);  // Sanji Yellow
        }
        else if(bn::keypad::start_pressed())
        {
            bn::backdrop::set_color(bn::color(4, 16, 28)); // Reset Ocean Blue
        }

        bn::core::update();
    }
}

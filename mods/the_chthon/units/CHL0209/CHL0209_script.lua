local Chthon = import('/mods/the_chthon/lua/chthon.lua')
local Creature = Chthon.Creature

-- What its hornets do when they get there: Hornet, in lua/arsenal.lua.
CHL0209 = ClassUnit(Creature) {
    Weapons = {
        Hornets = ClassWeapon(Chthon.Lob) {
            Throw = function(self, bone, target, at, exact)
                local proj = Chthon.Lob.Throw(self, bone, target, at, exact)
                if proj and not proj:BeenDestroyed() then
                    -- they go up, over whatever there is, and come down on it
                    local p, g, t = proj:GetPosition(), proj.NPGoal, proj.NPTime
                    local a = 9
                    proj:SetBallisticAcceleration(-a)
                    proj:SetVelocity((g[1] - p[1]) / t, (g[2] - p[2]) / t + 0.5 * a * t, (g[3] - p[3]) / t)
                end
                return proj
            end,
        },
    },

    OnStopBeingBuilt = function(self, builder, layer)
        Creature.OnStopBeingBuilt(self, builder, layer)
        self.Trash:Add(CreateAttachedEmitter(self, 'Nest', self.Army, Chthon.FX .. 'gnats_few_emit.bp'))
    end,
}

TypeClass = CHL0209

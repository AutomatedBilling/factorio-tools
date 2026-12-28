local function ghost(s,name,pos,dir,force)
  return assert(s.create_entity{name="entity-ghost",inner_name=name,position=pos,
    direction=dir or 0,force=force or "player",expires=false,snap_to_grid=false},name)
end

script.on_init(function()
  local s=game.surfaces[1]
  s.request_to_generate_chunks({64,0},4)
  s.force_generate_chunk_requests()
  for _,e in pairs(s.find_entities_filtered{area={{35,-58},{130,60}}}) do
    if e.valid and e.type~="character" then e.destroy() end
  end
  local tiles={}
  for x=36,129 do for y=-58,60 do
    tiles[#tiles+1]={name="grass-1",position={x,y}}
  end end
  s.set_tiles(tiles)
  s.always_day=true
  storage.trains={}
  storage.spared={}
  storage.built=0
  for i,y in ipairs{-48,-28,0,20,40,52,10} do
    local function put(name,x)
      return assert(s.create_entity{name=name,position={x,y},direction=4,force="player"},name)
    end
    for x=43,67,2 do put("straight-rail",x) end
    local engine=put("gromit-engine",60)
    if i~=6 then
      local wagon=put("cargo-wagon",53)
      assert(engine.train==wagon.train)
      wagon.insert{name="rail",count=i==3 and 1 or 50}
    end
    engine.get_fuel_inventory().insert{name="coal",count=25}
    engine.set_driver(s.create_entity{name="character",position={60,y+4},force="player"})
    remote.call("ghost-test","wake",engine)
    local plan={}
    local cost=0
    for j=1,(i==2 and 6 or 5) do
      local last=engine.train.front_end.make_copy()
      while last.move_natural() do end
      local want=(last.location.direction+((i==2 and j<=2) and 1 or 0))%16
      for _,ext in pairs(last.get_rail_extensions("rail")) do
        if i==4 and j==1 and ext.goal.direction==(want+1)%16 then storage.branch=ext end
        if ext.goal.direction==want then
          local r=assert(s.create_entity{name=ext.name,position=ext.position,direction=ext.direction,force="player",snap_to_grid=false})
          plan[j]=r
          cost=cost+r.prototype.items_to_place_this[1].count
        end
      end
      assert(plan[j])
    end
    for j=#plan,1,-1 do
      local r=plan[j]
      local name,pos,dir=r.name,r.position,r.direction
      r.destroy()
      plan[j]=ghost(s,name,pos,dir)
    end
    if i==4 then
      local b=storage.branch
      storage.fork=ghost(s,b.name,b.position,b.direction)
      cost=cost+prototypes.entity[b.name].items_to_place_this[1].count
    elseif i==7 then
      assert(s.create_entity{name="tree-01",position=plan[1].position})
      assert(plan[1].valid)
    elseif i==1 then
      storage.spared[1]=ghost(s,"small-electric-pole",{63.5,y+2.5})
      storage.spared[2]=ghost(s,"straight-rail",{85,y+1},4)
      storage.spared[3]=ghost(s,"straight-rail",{65,y+3},4,"enemy")
      storage.spared[4]=ghost(s,"rail-signal",{65.5,y+2.5},0)
    end
    storage.trains[i]={engine=engine,plan=plan,cost=cost}
  end
end)
script.on_event(defines.events.script_raised_revive,function(ev)
  storage.built=storage.built+1
  log("REVIVE "..game.tick.." "..ev.entity.name.." "..serpent.line(ev.entity.position))
end)
script.on_event(defines.events.on_tick,function(e)
  for i,row in ipairs(storage.trains) do
    local engine=row.engine
    local train=engine.train
    if i~=5 then train.speed=.2 end
    remote.call("ghost-test","drive",engine)
    if i==4 then assert(storage.fork.valid==row.plan[1].valid,"late fork") end
    if i==1 and e.tick>=18 and e.tick<=24 then
      game.take_screenshot{surface=engine.surface,position={engine.position.x+3,engine.position.y},
        resolution={768,512},zoom=4,path="ghost-"..e.tick..".png",show_gui=false,anti_alias=true}
    end
    if e.tick==170 then
      local left=0
      for _,g in ipairs(row.plan) do if g.valid then left=left+1 end end
      log("RESULT "..i.." ghosts "..left.." cost "..row.cost.." cargo "..train.get_item_count("rail"))
      if i==3 then assert(left==4 and train.get_item_count("rail")==0)
      elseif i==5 or i==7 then assert(left==5 and train.get_item_count("rail")==50)
      elseif i==6 then assert(left==5 and train.get_item_count("rail")==0)
      else assert(left==0 and train.get_item_count("rail")==50-row.cost,"row "..i) end
    end
  end
  if e.tick==171 then
    for i,g in ipairs(storage.spared) do assert(g.valid,"unexpected revival "..i) end
    assert(not storage.fork.valid)
    assert(storage.built==18,"unexpected count "..storage.built)
    log("Ghost run passed")
  end
end)
